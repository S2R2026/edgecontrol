"""Formules d'utilisateurs : stockage, résolution vers les autres modules, aperçu.

Chaque formule enregistrée porte le nom « user:<id> » partout où elle est choisie :

    loi            simulator.services.LAW_SOURCES « formula » (et « lib » pour la bibliothèque)
    coût           cost.COST_RESOLVERS « user »            → evaluate_cost("user:3", …)
    dynamique      plants.dynamics.DYN_RESOLVERS « user »   → plant.dynamics = "user:5"
    indicateur     simulator.metrics.EXTRA « user »         → scenario.measures = ["user:7", …]
    actionneur     plants.actuators.ACT_RESOLVERS « user »  → chaîne [{type: "user:9", params}]

La résolution vérifie le propriétaire quand on *choisit* une formule (owner_id fourni) ; à
l'exécution (owner_id = None), la formule déjà validée est simplement chargée.
"""
import json
import math
import random

from app.core.db import get_db
from app.modules.control_law import Node
from app.modules.plants import repository as plants_repo
from app.modules.plants.actuators import Actuator
from app.modules.plants.dynamics import Dynamics
from .expr import FormulaError, compile_expr
from .kinds import AGGREGATES, KINDS, STATE_VARS
from .library import LIBRARY


# ================================================================ stockage
def _c(conn=None):
    return conn if conn is not None else get_db()


def list_for(owner_id, kind=None, conn=None):
    sql, args = "SELECT * FROM user_formulas WHERE owner_id = ?", [owner_id]
    if kind:
        sql += " AND kind = ?"
        args.append(kind)
    return _c(conn).execute(sql + " ORDER BY id DESC", args).fetchall()


def get(fid, conn=None):
    try:
        return _c(conn).execute("SELECT * FROM user_formulas WHERE id = ?", (int(fid),)).fetchone()
    except (TypeError, ValueError):
        return None


def save(owner_id, kind, name, description, raw, fid=None, conn=None):
    if kind not in KINDS:
        raise FormulaError("Type de formule inconnu")
    name = (name or "").strip()[:80]
    if not name:
        raise FormulaError("Donnez un nom à la formule")
    spec = KINDS[kind].validate(raw)
    smoke_test(kind, spec)
    c = _c(conn)
    if fid:
        c.execute("UPDATE user_formulas SET name=?, description=?, spec=?, raw=?, updated_at=datetime('now') WHERE id=?",
                  (name, (description or "")[:300], json.dumps(spec), json.dumps(raw), fid))
        new_id = fid
    else:
        new_id = c.execute("INSERT INTO user_formulas (owner_id, kind, name, description, spec, raw) VALUES (?,?,?,?,?,?)",
                           (owner_id, kind, name, (description or "")[:300], json.dumps(spec), json.dumps(raw))).lastrowid
    c.commit()
    return new_id


def usage(row):
    """Ce qui empêche de supprimer une formule (plants qui l'utilisent)."""
    name = f"user:{row['id']}"
    if row["kind"] == "dynamics":
        return plants_repo.count_using("dynamics", name)
    if row["kind"] == "actuator":
        return plants_repo.count_using("actuators", name)
    return 0


def delete(row, conn=None):
    n = usage(row)
    if n:
        raise FormulaError(f"Utilisée par {n} plant(s) : changez-les d'abord")
    c = _c(conn)
    c.execute("DELETE FROM user_formulas WHERE id = ?", (row["id"],))
    c.commit()


def _load(ident, kind, owner_id):
    row = get(ident)
    if row is None or row["kind"] != kind:
        raise KeyError(f"user:{ident}")
    if owner_id is not None and row["owner_id"] != owner_id:
        raise PermissionError("Formule d'un autre utilisateur")
    return row, json.loads(row["spec"])


# ================================================================ objets
def cost_function(spec):
    fa = compile_expr(spec["theta_alpha"], KINDS["cost"].variables)
    fs = compile_expr(spec["theta_sigma"], KINDS["cost"].variables)

    def fn(alphas, sigmas, reference, dt):
        n = max(len(alphas), 1)
        sa = ss = 0.0
        for k, (a, s) in enumerate(zip(alphas, sigmas)):
            env = {"e": reference - a[0], "y": a[0], "ref": reference, "s": s, "t": (k + 1) * dt}
            env.update({f"a{i}": v for i, v in enumerate(a[:4])})
            sa += fa(env)
            ss += fs(env)
        return sa / n, ss / n
    return fn


def dynamics_class(row, spec):
    params, n = spec["params"], len(spec["equations"])
    names = [f"a{i}" for i in range(n)] + ["s", "t"] + list(params)
    fns = [compile_expr(e, names) for e in spec["equations"]]
    bounds = {int(k): v for k, v in spec.get("bounds", {}).items()}

    def derivative(self, a, s):
        env = {**self.p, "s": s, "t": 0.0}
        env.update({f"a{i}": v for i, v in enumerate(a)})
        return [f(env) for f in fns]

    def constrain(self, a):
        out = list(a)
        for i, (lo, hi) in bounds.items():
            if lo is not None:
                out[i] = max(out[i], lo)
            if hi is not None:
                out[i] = min(out[i], hi)
        return out

    return type(f"UserDynamics{row['id']}", (Dynamics,), {
        "label": row["name"], "description": " ; ".join(f"a{i}' = {e}" for i, e in enumerate(spec["equations"])),
        "state_dim": n, "defaults": dict(params), "initial_state": list(spec["initial"]),
        "visual": spec.get("visual", "gauge"), "state_labels": tuple(spec["states"]),
        "derivative": derivative, "constrain": constrain, "formula_id": row["id"]})


def actuator_class(row, spec):
    params = spec["params"]
    f = compile_expr(spec["expr"], KINDS["actuator"].variables + list(params))

    def apply(self, u, dt):
        return f({**self.p, "u": u, "y": self.y, "dt": dt, "t": self.t})

    return type(f"UserActuator{row['id']}", (Actuator,), {
        "label": row["name"], "description": f"y = {spec['expr']}",
        "params": {k: (v, -1e9, 1e9, "paramètre de la formule") for k, v in params.items()}, "apply": apply})


def metric_value(spec, out, sc, dt):
    from app.modules.scenarios.metrics import event_index
    f = compile_expr(spec["expr"], KINDS["metric"].variables)
    n = len(out["alpha"])
    if spec["window"] == "after_event":
        k0 = event_index(sc, dt)
        if k0 is None:
            return None
        ks = range(min(k0, n), n)
    elif spec["window"] == "during_failure":
        ks = [k for k in range(n) if out["cvm_down"][k]]
    elif spec["window"] == "steady":
        ks = range(int(n * 0.75), n)
    else:
        ks = range(n)
    applied = out.get("sigma_applied") or out["sigma"]
    vals = []
    for k in ks:
        a = out["alpha"][k]
        env = {"e": out["ref"][k] - a[0], "y": a[0], "ref": out["ref"][k], "s": out["sigma"][k],
               "u": applied[k] if k < len(applied) else out["sigma"][k], "t": (k + 1) * dt, "dt": dt,
               "down": 1.0 if out["cvm_down"][k] else 0.0}
        env.update({f"a{i}": v for i, v in enumerate(a[:4])})
        vals.append(f(env))
    vals = [v for v in vals if v == v and math.isfinite(v)]
    if not vals:
        return None
    agg = spec["aggregate"]
    if agg == "mean":
        return sum(vals) / len(vals)
    if agg == "integral":
        return sum(vals) * dt
    if agg == "sum":
        return sum(vals)
    if agg == "max":
        return max(vals)
    if agg == "min":
        return min(vals)
    if agg == "max_abs":
        return max(abs(v) for v in vals)
    if agg == "rms":
        return math.sqrt(sum(v * v for v in vals) / len(vals))
    return vals[-1]  # final


# ================================================================ sources inscrites dans les autres modules
class CostSource:
    def resolve(self, ident, owner_id=None):
        _, spec = _load(ident, "cost", owner_id)
        return cost_function(spec)

    def list(self, owner_id):
        return [(f"user:{r['id']}", r["name"]) for r in list_for(owner_id, "cost")] if owner_id else []


class DynamicsSource:
    def resolve(self, ident, owner_id=None):
        row, spec = _load(ident, "dynamics", owner_id)
        return dynamics_class(row, spec)

    def list(self, owner_id):
        out = []
        for r in (list_for(owner_id, "dynamics") if owner_id else []):
            try:
                out.append((f"user:{r['id']}", dynamics_class(r, json.loads(r["spec"]))))
            except FormulaError:
                pass
        return out


class ActuatorSource:
    def resolve(self, ident, owner_id=None):
        row, spec = _load(ident, "actuator", owner_id)
        return actuator_class(row, spec)

    def list(self, owner_id):
        return [(f"user:{r['id']}", actuator_class(r, json.loads(r["spec"])))
                for r in (list_for(owner_id, "actuator") if owner_id else [])]


class MetricSource:
    def compute(self, ident, out, sc, dt):
        _, spec = _load(ident, "metric", None)
        return metric_value(spec, out, sc, dt)

    def describe(self, owner_id):
        out = {}
        for r in list_for(owner_id, "metric"):
            spec = json.loads(r["spec"])
            out[f"user:{r['id']}"] = {"label": r["name"], "unit": spec.get("unit", ""), "better": spec["better"]}
        return out


class LawSource:
    """« formula:<id> » : loi enregistrée par l'utilisateur."""

    def resolve(self, ident, user):
        row, spec = _load(ident, "law", None)
        if user is not None and user["role"] != "admin" and row["owner_id"] != user["id"]:
            raise PermissionError("Formule d'un autre utilisateur")
        return Node.from_dict(spec["tree"]), row["name"]

    def list(self, user):
        return [{"id": f"formula:{r['id']}", "label": f"Formule : {r['name']}", "plant_id": None,
                 "law": json.loads(r["spec"])["expr"]} for r in list_for(user["id"], "law")]


class LibrarySource:
    """« lib:<clé> » : loi de la bibliothèque intégrée."""

    def resolve(self, ident, user):
        item = LIBRARY["law"][ident]
        return Node.from_dict(KINDS["law"].validate(item["raw"])["tree"]), item["name"]

    def list(self, user):
        return [{"id": f"lib:{k}", "label": f"Bibliothèque : {v['name']}", "plant_id": None, "law": v["raw"]["expr"]}
                for k, v in LIBRARY["law"].items()]


# ================================================================ essai et aperçu
def smoke_test(kind, spec):
    """Évalue la formule une fois sur des valeurs simples pour détecter une erreur évidente."""
    if kind == "dynamics":
        cls = dynamics_class({"id": 0, "name": "essai"}, spec)
        d = cls()
        der = d.derivative(list(spec["initial"]), 1.0)
        if not all(isinstance(v, float) for v in der):
            raise FormulaError("La dynamique ne renvoie pas des nombres")
    elif kind == "actuator":
        a = actuator_class({"id": 0, "name": "essai"}, spec)()
        a(1.0, 0.05)


def preview(kind, spec, plant=None):
    """Petites séries pour l'aperçu de la page Formules (aucune écriture)."""
    from app.modules.plants import services as plant_services
    if kind == "dynamics":
        d = dynamics_class({"id": 0, "name": "aperçu"}, spec)()
        dt, steps = 0.05, 200
        zero = d.run_scenario(lambda env: 0.0, steps, dt, reference=1.0)
        one = d.run_scenario(lambda env: 1.0, steps, dt, reference=1.0)
        return {"dt": dt, "series": [{"label": "σ = 0", "data": [a[0] for a in zero["alpha"]]},
                                     {"label": "σ = 1", "data": [a[0] for a in one["alpha"]]}],
                "note": "diverge" if zero["diverged"] or one["diverged"] else ""}
    if kind == "actuator":
        act = actuator_class({"id": 0, "name": "aperçu"}, spec)()
        dt = 0.05
        cmd = [0.0 if k < 20 else (2.0 if k < 100 else -1.0 + 2 * math.sin(k * 0.15)) for k in range(200)]
        out = [act(u, dt) for u in cmd]
        return {"dt": dt, "series": [{"label": "commande u", "data": cmd}, {"label": "sortie y", "data": out}], "note": ""}
    if plant is None:
        return {"note": "Choisissez un plant pour l'aperçu.", "series": []}
    d = plant_services.build_dynamics(plant)
    dt, steps = plant["dt"], plant["steps"]
    if kind == "law":
        law = Node.from_dict(spec["tree"]).compile()
        out = d.run_scenario(law, steps, dt, reference=plant["reference"], rng=random.Random(0))
        return {"dt": dt, "series": [{"label": "sortie α0", "data": [a[0] for a in out["alpha"]]},
                                     {"label": "référence", "data": out["ref"]}],
                "note": "diverge" if out["diverged"] else ""}
    pid = Node.from_dict(KINDS["law"].validate(LIBRARY["law"]["pid"]["raw"])["tree"]).compile()
    sc = {"disturbances": [{"t": steps * dt / 2, "amplitude": -0.3}], "failures": []}
    out = d.run_scenario(pid, steps, dt, reference=plant["reference"], disturbances=[(steps * dt / 2, -0.3)])
    if kind == "cost":
        th_a, th_s = cost_function(spec)(out["alpha"], out["sigma"], plant["reference"], dt)
        return {"dt": dt, "values": {"θα (moyenne)": th_a, "θσ (moyenne)": th_s}, "series": [],
                "note": "évalué sur la réponse du PID de la bibliothèque, avec un choc à mi-parcours"}
    if kind == "metric":
        v = metric_value(spec, out, sc, dt)
        return {"dt": dt, "values": {"valeur": v}, "series": [{"label": "sortie α0", "data": [a[0] for a in out["alpha"]]}],
                "note": "évalué sur la réponse du PID de la bibliothèque, avec un choc à mi-parcours"}
    return {"series": []}


def builtin_catalog(kind, owner_id):
    """Éléments intégrés (écrits en Python) à montrer à côté de la bibliothèque."""
    from app.modules.cost import COST_FUNCTIONS
    from app.modules.plants.actuators import ACTUATORS
    from app.modules.plants.dynamics import DYNAMICS
    from app.modules.scenarios.metrics import describe as metric_info
    if kind == "cost":
        return [(n, (f.__doc__ or "").strip().splitlines()[0]) for n, f in COST_FUNCTIONS.items()]
    if kind == "dynamics":
        return [(c.label, c.description) for _, c in DYNAMICS.items()]
    if kind == "actuator":
        return [(c.label, c.description) for _, c in ACTUATORS.items()]
    if kind == "metric":
        return [(v["label"], n) for n, v in metric_info().items()]
    return []


AGG_LABELS = AGGREGATES
STATE_NAMES = STATE_VARS
