"""Logique métier des plants (section 3.2)."""
import json
import random
import re
import uuid

from app.modules.control_law import Node
from app.modules.cost import evaluate_cost
from app.modules.vms import services as vms
from . import actuators as act
from . import dynamics as dyn
from . import repository as repo

LICENSE_RE = re.compile(r"^[A-Z0-9]{4}(-[A-Z0-9]{4}){3}$")


class RegistrationError(ValueError):
    pass


def validate_license(license_key, sla_accepted):
    """1re étape réalisée par la CVM : validation de l'identité et de la licence."""
    if not sla_accepted:
        raise RegistrationError("Le SLA doit être accepté.")
    if not LICENSE_RE.match(license_key or ""):
        raise RegistrationError("Licence invalide (format attendu : XXXX-XXXX-XXXX-XXXX).")


def register_plant(owner_id, form):
    """Enregistre un plant et retourne (plant_id, private_key_pem, model_source)."""
    validate_license(form.get("license_key", "").strip().upper(), form.get("sla") in ("on", "1", True))
    kind = form["dynamics"]
    try:
        cls = dyn.get_class(kind, owner_id)
    except (KeyError, PermissionError, ValueError):
        raise RegistrationError("Dynamique inconnue ou non autorisée")
    params = read_params(cls, form)
    edge_id, actuators = read_components(form, owner_id)

    steps = int(form.get("steps") or 200)
    dt = float(form.get("dt") or 0.05)
    if not (10 <= steps <= 2000) or not (0.001 <= dt <= 1.0):
        raise RegistrationError("Horizon K ∈ [10, 2000] et dt ∈ [0.001, 1].")

    idp = f"P-{uuid.uuid4().hex[:12].upper()}"
    private_pem, public_pem = vms.issue_plant_keys(idp)

    # association du modèle d'apprentissage d'un plant similaire
    similar = repo.find_similar_with_model(kind)
    model, source = (None, None)
    if similar is not None:
        model, source = similar["learning_model"], f"hérité de {similar['idp']}"
    else:
        source = "aucun — à apprendre par GP"

    plant_id = repo.insert({
        "idp": idp, "owner_id": owner_id,
        "name": form["name"].strip() or idp,
        "location": form.get("location", "").strip(),
        "dynamics": kind, "params": params,
        "reference": float(form.get("reference") or 1.0),
        "dt": dt, "steps": steps,
        "noise": max(0.0, float(form.get("noise") or 0.0)),
        "license_key": form["license_key"].strip().upper(),
        "public_key": public_pem,
        "learning_model": model, "model_source": source,
        "edge_id": edge_id, "actuators": actuators,
    })
    return plant_id, private_pem, source


def read_params(cls, form):
    params = {}
    for k, default in cls.defaults.items():
        raw = form.get(f"param_{k}", "")
        params[k] = float(raw) if raw not in ("", None) else default
    return params


def read_components(form, owner_id):
    """Edge de rattachement et chaîne d'actionneurs saisis dans le formulaire (JSON)."""
    edge_id = int(form["edge_id"]) if form.get("edge_id") else None
    if edge_id is not None and vms.get_edge(edge_id) is None:
        raise RegistrationError("Serveur edge inconnu")
    if edge_id is None:
        edges = vms.list_edges()
        edge_id = edges[0]["id"] if edges else None
    try:
        raw = json.loads(form.get("actuators_json") or "[]")
        actuators = act.validate_chain(raw, owner_id)
    except ValueError as e:
        raise RegistrationError(str(e))
    return edge_id, actuators


def update_config(plant, owner_id, form):
    cls = dyn.get_class(plant["dynamics"], None)
    params = read_params(cls, form)
    edge_id, actuators = read_components(form, owner_id)
    repo.update_config(plant["id"], edge_id, actuators, params)


def build_dynamics(plant):
    """Dynamique du plant avec ses composants : chaîne d'actionneurs et retard réseau de son edge."""
    d = dyn.build(plant["dynamics"], json.loads(plant["params"]))
    keys = plant.keys() if hasattr(plant, "keys") else plant
    d.actuator_spec = json.loads(plant["actuators"] or "[]") if "actuators" in keys else []
    d.delay_steps = vms.loop_delay_steps(plant["edge_id"], plant["dt"]) if "edge_id" in keys else 0
    return d


def reference_table(plant, every=10):
    """Table des valeurs de référence : valeur correcte attendue au pas k."""
    return [{"k": k, "t": round(k * plant["dt"], 3), "reference": plant["reference"]}
            for k in range(0, plant["steps"] + 1, every)]


def simulate_law(plant, tree_dict, seed=0):
    """Simule la boucle fermée avec une loi donnée (pour affichage)."""
    law = Node.from_dict(tree_dict).compile()
    d = build_dynamics(plant)
    return d.simulate(law, plant["reference"], plant["steps"], plant["dt"], plant["noise"], random.Random(seed))


def open_loop(plant):
    """Réponse sans commande (σ = 0) — analyse du comportement du plant."""
    d = build_dynamics(plant)
    return d.simulate(lambda env: 0.0, plant["reference"], plant["steps"], plant["dt"], 0.0)


def make_evaluator(plant, cost_fn="quadratic", epsilon=0.01):
    """évaluateur(tree, seed) -> θ pour ce plant (équation 5), partagé par les algorithmes."""
    dynamics = build_dynamics(plant)

    def evaluator(tree, seed):
        law = tree.compile()
        alphas, sigmas = dynamics.simulate(law, plant["reference"], plant["steps"], plant["dt"],
                                           plant["noise"], random.Random(seed))
        if len(alphas) < plant["steps"]:
            return 1e6
        return evaluate_cost(cost_fn, alphas, sigmas, plant["reference"], epsilon, plant["dt"])[0]
    return evaluator


def analyze(plant):
    """Analyse du comportement en boucle ouverte (σ = 0) et sous un échelon σ = 1."""
    d = build_dynamics(plant)
    zero = d.run_scenario(lambda env: 0.0, plant["steps"], plant["dt"], reference=plant["reference"])
    step = d.run_scenario(lambda env: 1.0, plant["steps"], plant["dt"], reference=plant["reference"])
    a0 = [x[0] for x in zero["alpha"]]
    s0 = [x[0] for x in step["alpha"]]
    grows = len(a0) > 10 and abs(a0[-1]) > 2 * max(abs(a0[len(a0) // 2]), 1e-6) and abs(a0[-1]) > 1
    unstable = bool(zero["diverged"] or grows)
    return {
        "dynamics": plant["dynamics"], "state_dim": d.state_dim, "reference": plant["reference"],
        "horizon_s": round(plant["steps"] * plant["dt"], 3), "noise": plant["noise"],
        "open_loop_final": round(a0[-1], 4) if a0 else None,
        "open_loop_unstable": unstable,
        "step_gain_estimate": None if unstable or step["diverged"] or not s0 else round(s0[-1] - (a0[-1] if a0 else 0), 4),
        "oscillatory": _turning_points(s0) >= 2 if s0 and not step["diverged"] else False,
    }


def _turning_points(xs):
    """Nombre d'extrema locaux significatifs (une réponse indicielle oscillante en a plusieurs)."""
    span = (max(xs) - min(xs)) or 1.0
    d = [b - a for a, b in zip(xs, xs[1:]) if abs(b - a) > 1e-6 * span]
    return sum(1 for a, b in zip(d, d[1:]) if a * b < 0)
