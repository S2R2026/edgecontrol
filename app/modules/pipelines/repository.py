import json

from app.core.db import get_db
from app.core.json_utils import json_safe


def _c(conn):
    return conn if conn is not None else get_db()


# ---------------------------------------------------------------- pipelines
def list_for(user, conn=None):
    sql = """SELECT p.*, pl.name AS plant_name, u.username AS owner,
                    (SELECT COUNT(*) FROM pipeline_runs r WHERE r.pipeline_id = p.id) AS n_runs
             FROM pipelines p JOIN plants pl ON pl.id = p.plant_id JOIN users u ON u.id = p.owner_id"""
    if user["role"] == "admin":
        return _c(conn).execute(sql + " ORDER BY p.id DESC").fetchall()
    return _c(conn).execute(sql + " WHERE p.owner_id = ? ORDER BY p.id DESC", (user["id"],)).fetchall()


def count_for(user, conn=None):
    if user["role"] == "admin":
        return _c(conn).execute("SELECT COUNT(*) FROM pipelines").fetchone()[0]
    return _c(conn).execute("SELECT COUNT(*) FROM pipelines WHERE owner_id = ?", (user["id"],)).fetchone()[0]


def get(pipeline_id, conn=None):
    return _c(conn).execute("SELECT * FROM pipelines WHERE id = ?", (pipeline_id,)).fetchone()


def save(owner_id, plant_id, name, definition, pipeline_id=None, conn=None):
    c = _c(conn)
    if pipeline_id:
        c.execute("UPDATE pipelines SET plant_id=?, name=?, definition=?, updated_at=datetime('now') WHERE id=?",
                  (plant_id, name, json.dumps(definition), pipeline_id))
        new_id = pipeline_id
    else:
        new_id = c.execute("INSERT INTO pipelines (owner_id, plant_id, name, definition) VALUES (?,?,?,?)",
                           (owner_id, plant_id, name, json.dumps(definition))).lastrowid
    c.commit()
    return new_id


def delete(pipeline_id, conn=None):
    c = _c(conn)
    c.execute("DELETE FROM pipelines WHERE id = ?", (pipeline_id,))
    c.commit()


# ---------------------------------------------------------------- exécutions
def create_run(pipeline, conn=None):
    c = _c(conn)
    n = len(json.loads(pipeline["definition"])["stages"])
    rid = c.execute(
        """INSERT INTO pipeline_runs (pipeline_id, owner_id, plant_id, definition, stages_state)
           VALUES (?,?,?,?,?)""",
        (pipeline["id"], pipeline["owner_id"], pipeline["plant_id"], pipeline["definition"],
         json.dumps([{"status": "pending", "summary": ""} for _ in range(n)])),
    ).lastrowid
    c.commit()
    return rid


def get_run(run_id, conn=None):
    return _c(conn).execute(
        """SELECT r.*, p.name AS pipeline_name, pl.name AS plant_name, pl.idp AS plant_idp, c.name AS cvm_name
           FROM pipeline_runs r JOIN pipelines p ON p.id = r.pipeline_id JOIN plants pl ON pl.id = r.plant_id
           LEFT JOIN cvms c ON c.id = r.cvm_id WHERE r.id = ?""", (run_id,)).fetchone()


def runs_for_pipeline(pipeline_id, conn=None):
    return _c(conn).execute("SELECT * FROM pipeline_runs WHERE pipeline_id = ? ORDER BY id DESC",
                            (pipeline_id,)).fetchall()


def recent_runs(user, limit=15, conn=None):
    sql = """SELECT r.*, p.name AS pipeline_name, pl.name AS plant_name FROM pipeline_runs r
             JOIN pipelines p ON p.id = r.pipeline_id JOIN plants pl ON pl.id = r.plant_id"""
    if user["role"] == "admin":
        return _c(conn).execute(sql + " ORDER BY r.id DESC LIMIT ?", (limit,)).fetchall()
    return _c(conn).execute(sql + " WHERE r.owner_id = ? ORDER BY r.id DESC LIMIT ?", (user["id"], limit)).fetchall()


def update_run(run_id, conn=None, **fields):
    c = _c(conn)
    fields = {k: (json.dumps(json_safe(v), allow_nan=False) if isinstance(v, (dict, list)) else v) for k, v in fields.items()}
    c.execute(f"UPDATE pipeline_runs SET {', '.join(f'{k} = ?' for k in fields)} WHERE id = ?",
              (*fields.values(), run_id))
    c.commit()


def run_status(run_id, conn=None):
    row = _c(conn).execute("SELECT status FROM pipeline_runs WHERE id = ?", (run_id,)).fetchone()
    return row["status"] if row else None


def add_event(run_id, stage_index, kind, payload, conn=None):
    c = _c(conn)
    c.execute("INSERT INTO pipeline_events (run_id, stage_index, kind, payload) VALUES (?,?,?,?)",
              (run_id, stage_index, kind, json.dumps(json_safe(payload), default=str, allow_nan=False)))
    c.commit()


def events_since(run_id, since_id=0, limit=2000, conn=None):
    return _c(conn).execute(
        "SELECT * FROM pipeline_events WHERE run_id = ? AND id > ? ORDER BY id LIMIT ?", (run_id, since_id, limit)
    ).fetchall()


def mark_interrupted(conn=None):
    c = _c(conn)
    for r in c.execute("SELECT id, cvm_id FROM pipeline_runs WHERE status IN ('queued','running','cancelling')").fetchall():
        c.execute("UPDATE pipeline_runs SET status = 'interrupted' WHERE id = ?", (r["id"],))
        if r["cvm_id"]:
            c.execute("UPDATE cvms SET status = 'free', plant_id = NULL WHERE id = ?", (r["cvm_id"],))
    c.commit()
