import json

from app.core.db import get_db


def _c(conn):
    return conn if conn is not None else get_db()


_SELECT = """SELECT e.*, p.name AS plant_name, p.idp AS plant_idp, u.username AS owner, c.name AS cvm_name
             FROM experiments e JOIN plants p ON p.id = e.plant_id JOIN users u ON u.id = e.owner_id
             LEFT JOIN cvms c ON c.id = e.cvm_id"""


def get(exp_id, conn=None):
    return _c(conn).execute(_SELECT + " WHERE e.id = ?", (exp_id,)).fetchone()


def list_for(user, conn=None):
    if user["role"] == "admin":
        return _c(conn).execute(_SELECT + " ORDER BY e.id DESC").fetchall()
    return _c(conn).execute(_SELECT + " WHERE e.owner_id = ? ORDER BY e.id DESC", (user["id"],)).fetchall()


def count_running(user, conn=None):
    sql = "SELECT COUNT(*) FROM experiments WHERE status IN ('queued','running')"
    if user["role"] == "admin":
        return _c(conn).execute(sql).fetchone()[0]
    return _c(conn).execute(sql + " AND owner_id = ?", (user["id"],)).fetchone()[0]


def create(owner_id, plant_id, cvm_id, cost_fn, epsilon, task_length, gp_params, ckpt_params, conn=None):
    c = _c(conn)
    cur = c.execute(
        """INSERT INTO experiments (owner_id, plant_id, cvm_id, cost_fn, epsilon, task_length, gp_params, ckpt_params)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (owner_id, plant_id, cvm_id, cost_fn, epsilon, task_length, json.dumps(gp_params), json.dumps(ckpt_params)),
    )
    c.commit()
    return cur.lastrowid


def update(exp_id, conn=None, **fields):
    c = _c(conn)
    cols = ", ".join(f"{k} = ?" for k in fields)
    c.execute(f"UPDATE experiments SET {cols} WHERE id = ?", (*fields.values(), exp_id))
    c.commit()


def status(exp_id, conn=None):
    row = _c(conn).execute("SELECT status FROM experiments WHERE id = ?", (exp_id,)).fetchone()
    return row["status"] if row else None


def log_generation(exp_id, entry, conn=None):
    c = _c(conn)
    c.execute(
        "INSERT OR REPLACE INTO experiment_generations VALUES (?, ?, ?, ?, ?)",
        (exp_id, entry["generation"], entry["best"], entry["mean"], entry["best_law"]),
    )
    c.commit()


def truncate_generations(exp_id, after_generation, conn=None):
    """Après un rollback/restart, les générations recalculées remplacent les anciennes."""
    c = _c(conn)
    c.execute("DELETE FROM experiment_generations WHERE experiment_id = ? AND generation > ?",
              (exp_id, after_generation))
    c.commit()


def generations(exp_id, conn=None):
    return _c(conn).execute(
        "SELECT * FROM experiment_generations WHERE experiment_id = ? ORDER BY generation", (exp_id,)
    ).fetchall()


def log_event(exp_id, kind, sim_time, detail=None, conn=None):
    c = _c(conn)
    c.execute("INSERT INTO experiment_events (experiment_id, kind, sim_time, detail) VALUES (?, ?, ?, ?)",
              (exp_id, kind, sim_time, json.dumps(detail or {})))
    c.commit()


def events(exp_id, conn=None):
    return _c(conn).execute(
        "SELECT * FROM experiment_events WHERE experiment_id = ? ORDER BY id", (exp_id,)
    ).fetchall()


def delete(exp_id, conn=None):
    c = _c(conn)
    c.execute("DELETE FROM experiments WHERE id = ?", (exp_id,))
    c.commit()


def mark_interrupted(conn=None):
    """Au redémarrage du serveur, les expériences en cours sont marquées interrompues
    et leurs CVM libérées."""
    c = _c(conn)
    rows = c.execute("SELECT id, cvm_id FROM experiments WHERE status IN ('queued','running','cancelling')").fetchall()
    for r in rows:
        c.execute("UPDATE experiments SET status = 'interrupted' WHERE id = ?", (r["id"],))
        if r["cvm_id"]:
            c.execute("UPDATE cvms SET status = 'free', plant_id = NULL WHERE id = ?", (r["cvm_id"],))
    c.commit()
