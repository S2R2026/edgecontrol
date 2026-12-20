import json

from app.core.db import get_db


def _c(conn):
    return conn if conn is not None else get_db()


def get(plant_id, conn=None):
    return _c(conn).execute(
        "SELECT p.*, u.username AS owner FROM plants p JOIN users u ON u.id = p.owner_id WHERE p.id = ?",
        (plant_id,),
    ).fetchone()


def list_for(user, conn=None):
    sql = "SELECT p.*, u.username AS owner FROM plants p JOIN users u ON u.id = p.owner_id"
    if user["role"] == "admin":
        return _c(conn).execute(sql + " ORDER BY p.id DESC").fetchall()
    return _c(conn).execute(sql + " WHERE p.owner_id = ? ORDER BY p.id DESC", (user["id"],)).fetchall()


def count_for(user, conn=None):
    if user["role"] == "admin":
        return _c(conn).execute("SELECT COUNT(*) FROM plants").fetchone()[0]
    return _c(conn).execute("SELECT COUNT(*) FROM plants WHERE owner_id = ?", (user["id"],)).fetchone()[0]


def insert(data, conn=None):
    c = _c(conn)
    cur = c.execute(
        """INSERT INTO plants (idp, owner_id, name, location, dynamics, params, reference, dt, steps,
                               noise, license_key, public_key, learning_model, model_source, edge_id, actuators)
           VALUES (:idp, :owner_id, :name, :location, :dynamics, :params, :reference, :dt, :steps,
                   :noise, :license_key, :public_key, :learning_model, :model_source, :edge_id, :actuators)""",
        {**data, "params": json.dumps(data["params"]), "actuators": json.dumps(data.get("actuators") or []),
         "edge_id": data.get("edge_id")},
    )
    c.commit()
    return cur.lastrowid


def update_config(plant_id, edge_id, actuators, params, conn=None):
    c = _c(conn)
    c.execute("UPDATE plants SET edge_id = ?, actuators = ?, params = ? WHERE id = ?",
              (edge_id, json.dumps(actuators), json.dumps(params), plant_id))
    c.commit()


def count_using(column, value, conn=None):
    """Nombre de plants qui utilisent une dynamique (column='dynamics') ou un actionneur donné."""
    c = _c(conn)
    if column == "dynamics":
        return c.execute("SELECT COUNT(*) FROM plants WHERE dynamics = ?", (value,)).fetchone()[0]
    return sum(1 for r in c.execute("SELECT actuators FROM plants").fetchall()
               if any(a.get("type") == value for a in json.loads(r[0] or "[]")))


def members_by_edge():
    """Pour la vue topologique de vms : {edge_id: [{id, name, link}]}, limité aux plants visibles."""
    from flask import g
    user = g.get("user")
    if user is None:
        return {}
    out = {}
    for p in list_for(user):
        if p["edge_id"]:
            out.setdefault(p["edge_id"], []).append({"id": p["id"], "name": p["name"], "link": f"/plants/{p['id']}"})
    return out


def set_learning_model(plant_id, tree_dict, source, conn=None):
    c = _c(conn)
    c.execute("UPDATE plants SET learning_model = ?, model_source = ? WHERE id = ?",
              (json.dumps(tree_dict) if tree_dict else None, source, plant_id))
    c.commit()


def find_similar_with_model(dynamics, exclude_id=None, conn=None):
    """Plant du même type disposant déjà d'un modèle appris."""
    return _c(conn).execute(
        """SELECT * FROM plants WHERE dynamics = ? AND learning_model IS NOT NULL AND id != ?
           ORDER BY id DESC LIMIT 1""",
        (dynamics, exclude_id or -1),
    ).fetchone()


def find_similar_models(dynamics, params, k=3, exclude_id=None, conn=None):
    """Base de cas (CBL) : les k plants du même type, dotés d'une loi apprise, les plus proches
    au sens de la distance logarithmique entre paramètres (voir gp/casebase.py)."""
    from app.modules.gp.casebase import plant_distance
    rows = _c(conn).execute(
        "SELECT * FROM plants WHERE dynamics = ? AND learning_model IS NOT NULL AND id != ?",
        (dynamics, exclude_id or -1)).fetchall()
    scored = []
    for r in rows:
        try:
            q = json.loads(r["params"]) if r["params"] else {}
        except (TypeError, ValueError):
            q = {}
        scored.append((plant_distance(params or {}, q) if params and q else 0.0, r["id"], r))
    scored.sort(key=lambda x: (x[0], -x[1]))
    return [(d, r) for d, _, r in scored[:k]]


def delete(plant_id, conn=None):
    c = _c(conn)
    c.execute("DELETE FROM plants WHERE id = ?", (plant_id,))
    c.commit()
