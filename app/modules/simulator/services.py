"""Résolution des sources de lois et exécution d'un scénario."""
import json

from flask import g

from app.core.db import get_db
from app.core.registry import Registry
from app.core.security import can_access
from app.modules.control_law import Node, ParseError, parse
from app.modules.cost import evaluate_cost
from app.modules.plants import dynamics as dyn
from app.modules.plants import repository as plants_repo
from . import metrics

MAX_STEPS = 20000


class SimError(ValueError):
    pass


def law_library(user, plant_id=None):
    """Lois disponibles pour l'utilisateur : modèles de plants, expériences, exécutions de pipeline."""
    db, out = get_db(), []
    for p in plants_repo.list_for(user):
        if p["learning_model"]:
            out.append({"id": f"plant:{p['id']}", "label": f"Modèle du plant {p['name']}", "plant_id": p["id"],
                        "law": str(Node.from_dict(json.loads(p["learning_model"])))})
    owner = "" if user["role"] == "admin" else " AND e.owner_id = ?"
    args = () if user["role"] == "admin" else (user["id"],)
    for e in db.execute(f"""SELECT e.id, e.plant_id, e.best_cost, e.best_law_str FROM experiments e
                           WHERE e.status = 'done'{owner} ORDER BY e.id DESC LIMIT 50""", args):
        out.append({"id": f"exp:{e['id']}", "label": f"Expérience #{e['id']} (θ={e['best_cost']:.3g})",
                    "plant_id": e["plant_id"], "law": e["best_law_str"]})
    owner = "" if user["role"] == "admin" else " AND r.owner_id = ?"
    try:
        rows = db.execute(f"""SELECT r.id, r.plant_id, r.best FROM pipeline_runs r
                              WHERE r.best IS NOT NULL{owner} ORDER BY r.id DESC LIMIT 50""", args).fetchall()
    except Exception:  # noqa: BLE001 — module pipelines désactivé
        rows = []
    for r in rows:
        b = json.loads(r["best"])
        out.append({"id": f"run:{r['id']}", "label": f"Pipeline #{r['id']} — {b['label']} (θ={b['cost']:.3g})",
                    "plant_id": r["plant_id"], "law": b["law_str"]})
    for _, src in LAW_SOURCES.items():
        try:
            out += src.list(user)
        except Exception:  # noqa: BLE001
            pass
    if plant_id:
        out.sort(key=lambda x: x.get("plant_id") not in (plant_id, None))
    return out


#: sources de lois supplémentaires : préfixe → objet avec resolve(ident, user) -> (Node, libellé) et list(user)
LAW_SOURCES = Registry("source de lois")


def resolve_law(source, expression=None):
    """Retourne (Node | None, libellé). None = boucle ouverte (σ = 0)."""
    if not source or source == "none":
        return None, "Boucle ouverte (σ = 0)"
    if source == "expr":
        try:
            node = parse(expression or "")
        except ParseError as e:
            raise SimError(f"Loi saisie : {e}")
        return node, "Loi saisie"
    kind, _, ident = source.partition(":")
    db = get_db()
    if kind == "plant":
        p = plants_repo.get(int(ident))
        if p is None or not can_access(p["owner_id"]) or not p["learning_model"]:
            raise SimError("Modèle de plant introuvable")
        return Node.from_dict(json.loads(p["learning_model"])), f"Modèle de {p['name']}"
    if kind == "exp":
        e = db.execute("SELECT owner_id, best_law FROM experiments WHERE id = ?", (int(ident),)).fetchone()
        if e is None or not can_access(e["owner_id"]) or not e["best_law"]:
            raise SimError("Expérience introuvable")
        return Node.from_dict(json.loads(e["best_law"])), f"Expérience #{ident}"
    if kind == "run":
        r = db.execute("SELECT owner_id, best FROM pipeline_runs WHERE id = ?", (int(ident),)).fetchone()
        if r is None or not can_access(r["owner_id"]) or not r["best"]:
            raise SimError("Exécution de pipeline introuvable")
        b = json.loads(r["best"])
        return Node.from_dict(b["law"]), f"Pipeline #{ident} ({b['label']})"
    if kind in LAW_SOURCES:
        try:
            return LAW_SOURCES.get(kind).resolve(ident, g.get("user"))
        except (KeyError, PermissionError, ValueError) as e:
            raise SimError(f"Loi introuvable : {e}")
    raise SimError("Source de loi inconnue")


def _num(v, default, lo, hi):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return default
    return min(max(v, lo), hi)


def run(payload):
    """payload : {plant_id | sandbox:{dynamics, params}, laws:[{source, expression}], scenario:{...}}."""
    sc = payload.get("scenario") or {}
    if payload.get("plant_id"):
        plant = plants_repo.get(int(payload["plant_id"]))
        if plant is None or not can_access(plant["owner_id"]):
            raise SimError("Plant introuvable")
        from app.modules.plants import services as plant_services
        d = plant_services.build_dynamics(plant)
        defaults = {"reference": plant["reference"], "dt": plant["dt"], "duration": plant["steps"] * plant["dt"],
                    "noise": plant["noise"]}
        title = plant["name"]
    else:
        sb = payload.get("sandbox") or {}
        name = sb.get("dynamics", "first_order")
        if name not in dyn.DYNAMICS:
            raise SimError("Dynamique inconnue")
        cls = dyn.DYNAMICS.get(name)
        params = {k: _num((sb.get("params") or {}).get(k), v, -1e6, 1e6) for k, v in cls.defaults.items()}
        d = cls(params)
        defaults = {"reference": 1.0, "dt": 0.05, "duration": 10.0, "noise": 0.0}
        title = f"Bac à sable — {cls.label}"

    dt = _num(sc.get("dt"), defaults["dt"], 0.001, 1.0)
    duration = _num(sc.get("duration"), defaults["duration"], dt * 10, 1e5)
    steps = int(duration / dt)
    if steps > MAX_STEPS:
        raise SimError(f"Trop de pas ({steps}) : augmentez dt ou réduisez la durée (max {MAX_STEPS}).")
    reference = _num(sc.get("reference"), defaults["reference"], -1e6, 1e6)
    noise = _num(sc.get("noise"), defaults["noise"], 0, 1e3)
    limit = _num(sc.get("sigma_limit"), dyn.SIGMA_LIMIT, 0.01, 1e6)
    fail_mode = sc.get("fail_mode") if sc.get("fail_mode") in ("hold", "zero") else "hold"
    clean = lambda items, keys: [tuple(_num(it.get(k), 0, -1e6, 1e6) for k in keys) for it in (items or [])[:50]]
    ref_steps = clean(sc.get("ref_steps"), ("t", "value"))
    disturbances = clean(sc.get("disturbances"), ("t", "amplitude"))
    failures = [(t, max(d_, 0)) for t, d_ in clean(sc.get("failures"), ("t", "duration"))]
    seed = int(_num(sc.get("seed"), 0, 0, 10 ** 9))

    import random
    runs = []
    for spec in (payload.get("laws") or [{"source": "none"}])[:2]:
        node, label = resolve_law(spec.get("source"), spec.get("expression"))
        law = node.compile() if node is not None else (lambda env: 0.0)
        out = d.run_scenario(law, steps, dt, reference=reference, ref_steps=ref_steps, disturbances=disturbances,
                             failures=failures, fail_mode=fail_mode, noise=noise, rng=random.Random(seed),
                             sigma_limit=limit)
        y = [a[0] for a in out["alpha"]]
        theta = None if out["diverged"] else evaluate_cost(
            "quadratic", out["alpha"], out["sigma"], reference, _num(sc.get("epsilon"), 0.01, 0, 10), dt)[0]
        runs.append({"label": label, "law": str(node) if node is not None else "σ = 0",
                     "alpha": out["alpha"], "sigma": out["sigma"], "sigma_applied": out.get("sigma_applied"),
                     "error": out["error"], "ref": out["ref"],
                     "cvm_down": out["cvm_down"], "diverged": out["diverged"], "theta": theta,
                     "metrics": metrics.compute(y, out["ref"], out["sigma"], dt, out["diverged"])})
    return {
        "title": title, "dt": dt, "steps": steps,
        "visual": {"kind": d.visual, "labels": list(d.state_labels), "params": d.p, "dims": d.state_dim},
        "sigma_limit": limit, "runs": runs, "metric_info": metrics.describe(),
        "scenario": {"reference": reference, "ref_steps": ref_steps, "disturbances": disturbances,
                     "failures": failures, "fail_mode": fail_mode, "noise": noise},
    }
