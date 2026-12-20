import json

from app.core.db import get_db
from .tools import TOOLS

ROLES = ("planner", "tuner", "supervisor")
AUTONOMIES = ("advisor", "supervised", "autonomous")
OBJECTIVES = ("balanced", "tracking", "energy", "robust")


def _c(conn):
    return conn if conn is not None else get_db()


def list_for(user_id, conn=None):
    return _c(conn).execute(
        """SELECT a.*, l.name AS llm_name, l.model AS llm_model FROM agents a
           LEFT JOIN llm_configs l ON l.id = a.llm_config_id WHERE a.owner_id = ? ORDER BY a.id""", (user_id,)
    ).fetchall()


def get(agent_id, conn=None):
    return _c(conn).execute("SELECT * FROM agents WHERE id = ?", (agent_id,)).fetchone()


def save(owner_id, form, agent_id=None, conn=None):
    tools = [t for t in form.getlist("tools") if t in TOOLS and t != "finish"] if hasattr(form, "getlist") \
        else [t for t in form.get("tools", []) if t in TOOLS]
    if not tools:
        raise ValueError("Choisissez au moins un outil")
    role, autonomy, objective = form.get("role"), form.get("autonomy"), form.get("objective")
    if role not in ROLES or autonomy not in AUTONOMIES or objective not in OBJECTIVES:
        raise ValueError("Rôle, autonomie ou objectif invalide")
    llm_id = int(form["llm_config_id"]) if form.get("llm_config_id") else None
    if llm_id:
        row = _c(conn).execute("SELECT owner_id FROM llm_configs WHERE id = ?", (llm_id,)).fetchone()
        if row is None or row["owner_id"] != owner_id:
            raise ValueError("Configuration LLM invalide")
    vals = ((form.get("name") or "Agent").strip()[:80], llm_id, role, (form.get("instructions") or "")[:2000],
            autonomy, objective, json.dumps(tools),
            min(max(int(form.get("max_steps") or 10), 1), 30), min(max(int(form.get("max_rounds") or 1), 0), 5))
    c = _c(conn)
    if agent_id:
        c.execute("""UPDATE agents SET name=?, llm_config_id=?, role=?, instructions=?, autonomy=?, objective=?,
                     tools=?, max_steps=?, max_rounds=? WHERE id=?""", (*vals, agent_id))
        new_id = agent_id
    else:
        new_id = c.execute("""INSERT INTO agents (name, llm_config_id, role, instructions, autonomy, objective, tools,
                              max_steps, max_rounds, owner_id) VALUES (?,?,?,?,?,?,?,?,?,?)""",
                           (*vals, owner_id)).lastrowid
    c.commit()
    return new_id


def delete(agent_id, conn=None):
    c = _c(conn)
    c.execute("DELETE FROM agents WHERE id = ?", (agent_id,))
    c.commit()


PRESETS = {
    "planner": ["analyze_plant", "list_vms", "choose_vm", "set_objective", "select_algorithms",
                "configure_checkpoint", "propose_law"],
    "tuner": ["analyze_plant", "list_algorithms", "select_algorithms", "evaluate_law", "propose_law"],
    "supervisor": ["get_results", "request_rerun", "evaluate_law"],
}
