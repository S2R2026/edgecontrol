"""Boucle d'un agent : observation → LLM → appel d'outil → résultat, jusqu'à `finish`."""
import json

from app.modules.llm import services as llm_services
from .tools import TOOLS, ToolError

ROLES = {
    "planner": "You plan how to learn a control law for a remote plant controlled from an edge server.",
    "tuner": "You tune algorithm hyper-parameters to minimise the control cost theta.",
    "supervisor": "You review results of several learning algorithms and decide whether a rerun is worth it.",
}
OBJECTIVES = {
    "tracking": "Priority: follow the reference closely (small epsilon).",
    "energy": "Priority: save actuator energy (larger epsilon).",
    "balanced": "Balance tracking quality and actuator effort.",
    "robust": "Prefer laws robust to noise and CVM failures; keep checkpoints frequent.",
}
AUTONOMY = {
    "advisor": "You are an ADVISOR: your write-actions are recorded as suggestions only.",
    "supervised": "You are SUPERVISED: your actions are applied within strict limits.",
    "autonomous": "You are AUTONOMOUS: your actions are applied within wide limits.",
}


def system_prompt(agent, phase, allowed):
    specs = [TOOLS.get(n).spec() for n in allowed]
    return "\n".join([
        ROLES.get(agent["role"], ROLES["planner"]),
        OBJECTIVES.get(agent["objective"], OBJECTIVES["balanced"]),
        AUTONOMY.get(agent["autonomy"], AUTONOMY["supervised"]),
        f"Current phase: {phase}.",
        "Tools (call exactly one per reply):", json.dumps(specs, ensure_ascii=False),
        'Reply ONLY with JSON: {"thought": "<short reasoning>", "tool": "<tool name>", "args": {...}}.',
        'Call "finish" with a summary when done.',
        ("Operator instructions: " + agent["instructions"]) if agent["instructions"] else "",
    ])


def allowed_tools(agent, phase):
    names = json.loads(agent["tools"]) if isinstance(agent["tools"], str) else list(agent["tools"])
    return [n for n in names + ["finish"] if n in TOOLS and phase in TOOLS.get(n).phases]


def run_agent(agent, phase, ctx, emit=None):
    """Exécute l'agent sur une phase ('plan' | 'review'). Retourne le résumé final.

    emit(kind, payload) reçoit chaque étape : {step, thought, tool, args, result, applied, error}.
    """
    emit = emit or (lambda *a: None)
    ctx.phase, ctx.autonomy, ctx.max_rounds = phase, agent["autonomy"], agent["max_rounds"]
    allowed = list(dict.fromkeys(allowed_tools(agent, phase)))
    client = llm_services.get_client(agent["llm_config_id"], agent["owner_id"], purpose=f"agent:{phase}")
    system = system_prompt(agent, phase, allowed)
    history, failures = [], 0
    emit("agent_start", {"agent": agent["name"], "phase": phase, "llm": client.label, "autonomy": agent["autonomy"],
                         "tools": allowed})

    for step in range(1, int(agent["max_steps"]) + 1):
        observation = {"task": "agent_step", "phase": phase, "role": agent["role"], "objective": agent["objective"],
                       "autonomy": agent["autonomy"], "allowed_tools": allowed, "state": ctx.summary(),
                       "history": history[-8:]}
        rec = {"step": step}
        try:
            reply = client.complete_json(system, json.dumps(observation, ensure_ascii=False, default=str), seed=step)
            name, args = reply.get("tool"), reply.get("args") or {}
            rec.update(thought=str(reply.get("thought", ""))[:600], tool=name, args=args)
            if name not in allowed:
                raise ToolError(f"outil non autorisé : {name}")
            t = TOOLS.get(name)
            if t.writes and agent["autonomy"] == "advisor":
                ctx.suggestions.append({"tool": name, "args": args})
                rec.update(result={"suggestion": True}, applied=False)
            else:
                rec.update(result=t.fn(ctx, args), applied=t.writes)
            failures = 0
        except Exception as e:  # noqa: BLE001 — l'erreur est montrée à l'agent au tour suivant
            failures += 1
            rec.update(error=str(e)[:400], applied=False)
            rec.setdefault("tool", None)
        history.append({"tool": rec.get("tool"), "args": rec.get("args"), "result": rec.get("result"),
                        "error": rec.get("error")})
        emit("agent_step", rec)
        if rec.get("tool") == "finish" and not rec.get("error"):
            return rec["result"]["summary"]
        if failures >= 3:
            emit("agent_end", {"reason": "trois erreurs consécutives"})
            return "Arrêt : trois erreurs consécutives."
    emit("agent_end", {"reason": "nombre maximal d'étapes"})
    return "Arrêt : nombre maximal d'étapes atteint."
