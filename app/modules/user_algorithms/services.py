"""Enregistrement, validation et résolution des algorithmes personnalisés."""
import json
import re

from flask import current_app

from app.core.db import get_db
from app.modules.control_law import ParseError, parse
from app.modules.vms import crypto
from . import protocol
from .engines import AskTellAlgorithm, TemplateAlgorithm, render_template

KINDS = ("template", "external_api", "python")
NAME_RE = re.compile(r"^[a-z_][a-z0-9_]{0,15}$")
MAX_CODE = 64 * 1024


class AlgoError(ValueError):
    pass


def _c(conn):
    return conn if conn is not None else get_db()


def list_for(owner_id, conn=None):
    return _c(conn).execute("SELECT * FROM user_algorithms WHERE owner_id = ? ORDER BY id", (owner_id,)).fetchall()


def get(algo_id, conn=None):
    return _c(conn).execute("SELECT * FROM user_algorithms WHERE id = ?", (algo_id,)).fetchone()


def python_allowed(user):
    return bool(current_app.config.get("ALLOW_PYTHON_ALGORITHMS")) and user is not None and user["role"] == "admin"


# ---------------------------------------------------------------- validation
def validate_template(template, params):
    if not template or len(template) > 2000:
        raise AlgoError("Modèle vide ou trop long")
    if not isinstance(params, list) or not 1 <= len(params) <= 10:
        raise AlgoError("Entre 1 et 10 paramètres")
    clean, names = [], set()
    for p in params:
        name = str(p.get("name", "")).strip()
        if not NAME_RE.match(name) or name in names:
            raise AlgoError(f"Nom de paramètre invalide ou en double : {name!r}")
        lo, hi = float(p.get("min")), float(p.get("max"))
        if not lo < hi:
            raise AlgoError(f"{name} : il faut min < max")
        item = {"name": name, "min": lo, "max": hi}
        if p.get("init") not in (None, ""):
            item["init"] = float(p["init"])
        names.add(name)
        clean.append(item)
    used = set(re.findall(r"\{([a-z_][a-z0-9_]*)\}", template))
    if used - names:
        raise AlgoError(f"Paramètres utilisés mais non déclarés : {', '.join(sorted(used - names))}")
    if names - used:
        raise AlgoError(f"Paramètres déclarés mais absents du modèle : {', '.join(sorted(names - used))}")
    try:
        mid = [(p["min"] + p["max"]) / 2 for p in clean]
        parse(render_template(template, [p["name"] for p in clean], mid))
    except ParseError as e:
        raise AlgoError(f"Modèle invalide : {e}")
    return {"template": template, "params": clean}


def parse_params_text(text):
    """Une ligne par paramètre : « nom min max [initial] »."""
    out = []
    for i, line in enumerate(l for l in text.splitlines() if l.strip() and not l.strip().startswith("#")):
        parts = line.replace(",", " ").replace(";", " ").split()
        if len(parts) not in (3, 4):
            raise AlgoError(f"Ligne {i + 1} : attendu « nom min max [initial] »")
        item = {"name": parts[0], "min": parts[1], "max": parts[2]}
        if len(parts) == 4:
            item["init"] = parts[3]
        out.append(item)
    return out


def params_to_text(params):
    return "\n".join(f"{p['name']} {p['min']:g} {p['max']:g}" + (f" {p['init']:g}" if "init" in p else "") for p in params)


def spec_from_upload(kind, filename, data):
    """Fichier téléversé : .json (modèle ou API) ou .py (script)."""
    if len(data) > MAX_CODE:
        raise AlgoError("Fichier trop volumineux (64 Ko maximum)")
    text = data.decode("utf-8", errors="strict")
    if filename.endswith(".py"):
        return {"kind": "python", "code": text}
    try:
        obj = json.loads(text)
    except ValueError:
        raise AlgoError("Le fichier .json n'est pas valide")
    return {"kind": obj.get("kind", kind), **obj}


def save(user, form, upload=None, algo_id=None, conn=None):
    data = dict(form)
    if upload is not None and upload.filename:
        data.update(spec_from_upload(data.get("kind", "template"), upload.filename, upload.read()))
    kind = data.get("kind")
    if kind not in KINDS:
        raise AlgoError("Type d'algorithme inconnu")
    name = (data.get("name") or "").strip()[:80] or f"Algorithme {kind}"
    description = (data.get("description") or "").strip()[:500]
    secret, code = None, None
    if kind == "template":
        params = data.get("params")
        if not params and data.get("params_text"):
            params = parse_params_text(data["params_text"])
        if isinstance(params, str):
            params = json.loads(params or "[]")
        spec = validate_template(data.get("template", ""), params)
    elif kind == "external_api":
        url = (data.get("url") or "").strip()
        protocol.check_url(url, allow_private=True)          # forme seulement ; l'adresse est revérifiée à l'appel
        static = data.get("static_params") or {}
        if isinstance(static, str):
            static = json.loads(static or "{}")
        spec = {"url": url, "static_params": static}
        if data.get("token"):
            secret = crypto.encrypt(current_app.config["SECRET_KEY"], data["token"])
    else:
        if not python_allowed(user):
            raise AlgoError("Les scripts Python sont désactivés (réservés aux administrateurs quand "
                            "EDGE_ALLOW_PYTHON_ALGOS=1).")
        code = data.get("code") or ""
        if "def propose" not in code or len(code) > MAX_CODE:
            raise AlgoError("Le script doit définir propose(request) et faire moins de 64 Ko")
        static = data.get("static_params") or {}
        spec = {"static_params": json.loads(static) if isinstance(static, str) and static else (static or {})}
    c = _c(conn)
    if algo_id:
        row = get(algo_id, c)
        c.execute("""UPDATE user_algorithms SET name=?, kind=?, description=?, spec=?, secret_enc=?, code=?,
                     updated_at=datetime('now') WHERE id=?""",
                  (name, kind, description, json.dumps(spec), secret or row["secret_enc"], code, algo_id))
        new_id = algo_id
    else:
        new_id = c.execute("""INSERT INTO user_algorithms (owner_id, name, kind, description, spec, secret_enc, code)
                              VALUES (?,?,?,?,?,?,?)""",
                           (user["id"], name, kind, description, json.dumps(spec), secret, code)).lastrowid
    c.commit()
    return new_id


def delete(algo_id, conn=None):
    c = _c(conn)
    c.execute("DELETE FROM user_algorithms WHERE id = ?", (algo_id,))
    c.commit()


def save_test(algo_id, result, conn=None):
    c = _c(conn)
    c.execute("UPDATE user_algorithms SET last_test = ? WHERE id = ?", (json.dumps(result), algo_id))
    c.commit()


# ---------------------------------------------------------------- résolution
def make_class(row):
    spec = json.loads(row["spec"])
    attrs = {"label": row["name"], "description": row["description"] or f"Algorithme personnalisé ({row['kind']})",
             "spec": spec, "row_id": row["id"]}
    if row["kind"] == "template":
        base = TemplateAlgorithm
        attrs["description"] += f" — modèle : {spec['template']}"
    else:
        base = AskTellAlgorithm
        attrs.update(kind=row["kind"], code=row["code"],
                     allow_private=bool(current_app.config.get("ALLOW_PRIVATE_ALGO_URLS")),
                     token=crypto.decrypt(current_app.config["SECRET_KEY"], row["secret_enc"]) if row["secret_enc"] else None)
    return type(f"UserAlgorithm{row['id']}", (base,), attrs)


class UserAlgorithmSource:
    """Source « user » pour algorithms.resolve : « user:12 » → classe de l'algorithme n° 12."""

    def resolve(self, ident, owner_id):
        row = get(int(ident))
        if row is None:
            raise KeyError(f"user:{ident}")
        if owner_id is not None and row["owner_id"] != owner_id:
            raise PermissionError("Algorithme d'un autre utilisateur")
        if row["kind"] == "python" and not current_app.config.get("ALLOW_PYTHON_ALGORITHMS"):
            raise PermissionError("Scripts Python désactivés")
        return make_class(row)

    def list(self, owner_id):
        if owner_id is None:
            return []
        out = []
        for row in list_for(owner_id):
            if row["kind"] == "python" and not current_app.config.get("ALLOW_PYTHON_ALGORITHMS"):
                continue
            out.append((f"user:{row['id']}", make_class(row)))
        return out


# ---------------------------------------------------------------- essai
def test_run(owner_id, algo_id, plant, iterations=5):
    """Exécute quelques itérations sur un plant (sans CVM ni checkpoint) pour vérifier l'algorithme."""
    import time
    from app.modules.algorithms import build_algorithm
    from app.modules.plants import services as plant_services
    log = []
    t0 = time.time()
    n = max(1, min(int(iterations), 10))
    algo = build_algorithm(f"user:{algo_id}", {"iterations": n, "pop_size": 10, "candidates": 4},
                           plant_services.make_evaluator(plant), plant_services.build_dynamics(plant).state_dim,
                           context={"plant_summary": plant_services.analyze(plant),
                                    "log": lambda k, m: log.append(m)}, owner_id=owner_id)
    algo.run()
    result = {"plant": plant["name"], "best_cost": algo.best_cost, "best_law": str(algo.best),
              "iterations": algo.generation, "evaluations": algo.evaluations, "stop_reason": algo.stop_reason,
              "history": [{"generation": h["generation"], "best": h["best"]} for h in algo.history],
              "log": log[-20:], "duration_ms": int((time.time() - t0) * 1000)}
    save_test(algo_id, result)
    return result
