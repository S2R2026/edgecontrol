"""Réglages par défaut du Studio : préréglages d'hyperparamètres, gabarits de pipeline, agents types.

POINT D'EXTENSION : ajouter un préréglage = une entrée dans PRESETS[algorithme] ;
un gabarit de pipeline = une fonction dans PIPELINE_TEMPLATES.
"""

#: Préréglages d'hyperparamètres. Les clés absentes gardent la valeur par défaut de l'algorithme.
PRESETS = {
    "gp": {
        "rapide": {"pop_size": 24, "max_generations": 10, "max_depth": 5, "pid_terms": True},
        "equilibre": {"pop_size": 40, "max_generations": 30, "max_depth": 7, "pid_terms": True},
        "approfondi": {"pop_size": 120, "max_generations": 80, "max_depth": 9, "pid_terms": True,
                       "stagnation_generations": 15},
    },
    "pid_de": {"rapide": {"pop_size": 12, "iterations": 12}, "equilibre": {}, "approfondi": {"pop_size": 40, "iterations": 80}},
    "pid_pso": {"rapide": {"pop_size": 12, "iterations": 12}, "equilibre": {}, "approfondi": {"pop_size": 40, "iterations": 80}},
    "random_search": {"rapide": {"batch": 15, "iterations": 8}, "equilibre": {}, "approfondi": {"batch": 60, "iterations": 60}},
    "llm_search": {"rapide": {"candidates": 4, "iterations": 4}, "equilibre": {}, "approfondi": {"candidates": 10, "iterations": 25}},
}
#: Préréglage générique pour les algorithmes sans entrée (dont les algorithmes personnels).
GENERIC = {"rapide": {"iterations": 5, "pop_size": 12}, "equilibre": {}, "approfondi": {"iterations": 40}}
PRESET_LABELS = {"rapide": "Rapide", "equilibre": "Équilibré", "approfondi": "Approfondi"}

#: Paramètres montrés en mode guidé ; les autres n'apparaissent qu'en mode expert.
ESSENTIAL = {"pop_size", "max_generations", "iterations", "candidates", "batch", "pid_terms", "selection"}

#: Algorithmes cochés par défaut pour un débutant.
DEFAULT_ALGORITHMS = ["gp", "pid_de"]


def presets_for(name, params):
    """Préréglages d'un algorithme, restreints à ses paramètres réels."""
    names = {p["name"] for p in params}
    table = PRESETS.get(name, GENERIC)
    return {k: {p: v for p, v in table.get(k, {}).items() if p in names} for k in PRESET_LABELS}


# ---------------------------------------------------------------- pipelines
CHECKPOINT_DEFAULTS = {"enabled": True, "eta": 0.02, "phi_c": 0.5, "interval": 0, "p_rollback": 0.9,
                       "rollback_cost": 0.5, "restart_cost": 2.0}


def _base(agent_plan=None, agent_review=None):
    stages = [{"type": "plant", "config": {}}]
    if agent_plan:
        stages.append({"type": "agent", "config": {"agent_id": agent_plan, "phase": "plan"}})
    stages += [{"type": "vm", "config": {"policy": "fastest", "cvm_id": None}},
               {"type": "checkpoint", "config": dict(CHECKPOINT_DEFAULTS)},
               {"type": "algorithms", "config": {"cost_fn": "quadratic", "epsilon": 0.01, "task_length": 60000,
                                                 "use_plant_model": True, "llm_config_id": None}}]
    if agent_review:
        stages.append({"type": "agent", "config": {"agent_id": agent_review, "phase": "review"}})
    stages.append({"type": "deploy", "config": {"promote": "if_better", "sign": True}})
    return stages


PIPELINE_TEMPLATES = {
    "simple": {"label": "Direct", "description": "Algorithmes sur la CVM, checkpoints, déploiement. Sans agent.",
               "build": lambda a: _base()},
    "planned": {"label": "Agent planificateur", "description": "Un agent règle le plan avant les algorithmes.",
                "build": lambda a: _base(agent_plan=a)},
    "supervised": {"label": "Planifier et réviser", "description": "Un agent planifie, puis révise les résultats et peut relancer.",
                   "build": lambda a: _base(agent_plan=a, agent_review=a)},
}

#: Agent créé en un clic depuis le Studio.
AGENT_PRESETS = {
    "planner": {"name": "Planificateur", "role": "planner", "objective": "balanced", "autonomy": "supervised",
                "tools": ["analyze_plant", "list_algorithms", "list_vms", "evaluate_law", "choose_vm", "set_objective",
                          "select_algorithms", "configure_checkpoint", "propose_law", "get_results", "request_rerun"],
                "max_steps": 10, "max_rounds": 1},
}
