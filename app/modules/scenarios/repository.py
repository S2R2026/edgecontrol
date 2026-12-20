import json

from app.core.db import get_db


def _c(conn):
    return conn if conn is not None else get_db()


# ---------------------------------------------------------------- scénarios personnalisés
def list_scenarios(owner_id, conn=None):
    return _c(conn).execute("SELECT * FROM user_scenarios WHERE owner_id = ? ORDER BY id DESC", (owner_id,)).fetchall()


def get_scenario(sid, conn=None):
    return _c(conn).execute("SELECT * FROM user_scenarios WHERE id = ?", (sid,)).fetchone()


def save_scenario(owner_id, name, description, definition, conn=None):
    c = _c(conn)
    sid = c.execute("INSERT INTO user_scenarios (owner_id, name, description, definition) VALUES (?,?,?,?)",
                    (owner_id, name, description, json.dumps(definition))).lastrowid
    c.commit()
    return sid


def delete_scenario(sid, conn=None):
    c = _c(conn)
    c.execute("DELETE FROM user_scenarios WHERE id = ?", (sid,))
    c.commit()


# ---------------------------------------------------------------- campagnes
def create_campaign(owner_id, plant_id, name, definition, conn=None):
    c = _c(conn)
    cid = c.execute("INSERT INTO campaigns (owner_id, plant_id, name, definition) VALUES (?,?,?,?)",
                    (owner_id, plant_id, name, json.dumps(definition))).lastrowid
    c.commit()
    return cid


def get_campaign(cid, conn=None):
    return _c(conn).execute(
        """SELECT c.*, p.name AS plant_name, p.dynamics AS plant_dynamics, u.username AS owner FROM campaigns c
           JOIN plants p ON p.id = c.plant_id JOIN users u ON u.id = c.owner_id WHERE c.id = ?""", (cid,)).fetchone()


def list_campaigns(user, conn=None):
    sql = """SELECT c.id, c.name, c.status, c.progress, c.total, c.created_at, c.owner_id, p.name AS plant_name,
                    u.username AS owner FROM campaigns c JOIN plants p ON p.id = c.plant_id JOIN users u ON u.id = c.owner_id"""
    if user["role"] == "admin":
        return _c(conn).execute(sql + " ORDER BY c.id DESC").fetchall()
    return _c(conn).execute(sql + " WHERE c.owner_id = ? ORDER BY c.id DESC", (user["id"],)).fetchall()


def count_campaigns(user, conn=None):
    return len(list_campaigns(user, conn))


def update_campaign(cid, conn=None, **fields):
    c = _c(conn)
    c.execute(f"UPDATE campaigns SET {', '.join(f'{k} = ?' for k in fields)} WHERE id = ?", (*fields.values(), cid))
    c.commit()


def delete_campaign(cid, conn=None):
    c = _c(conn)
    c.execute("DELETE FROM campaigns WHERE id = ?", (cid,))
    c.commit()
