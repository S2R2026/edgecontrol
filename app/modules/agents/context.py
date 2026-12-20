"""État partagé entre un pipeline et ses agents."""
import copy

# Limites appliquées selon le niveau d'autonomie (l'agent ne peut pas les dépasser)
BOUNDS = {
    "advisor":    {"iterations": 0,   "pop_size": 0,   "algorithms": 0, "reruns": 0},
    "supervised": {"iterations": 60,  "pop_size": 100, "algorithms": 3, "reruns": 1},
    "autonomous": {"iterations": 300, "pop_size": 400, "algorithms": 5, "reruns": 5},
}

DEFAULT_PLAN = {
    "algorithms": [{"name": "gp", "params": {}}],
    "epsilon": 0.01,
    "cost_fn": "quadratic",
    "vm": {"policy": "fastest", "cvm_id": None},
    "checkpoint": {"enabled": True, "eta": 0.02, "phi_c": 0.5, "interval": 0, "p_rollback": 0.9,
                   "rollback_cost": 0.5, "restart_cost": 2.0},
    "task_length": 60000.0,
    "seeds": [],
}


class AgentContext:
    def __init__(self, plant, owner_id, plan=None, results=None, log=None):
        self.plant = dict(plant)
        self.owner_id = owner_id
        self.plan = copy.deepcopy(plan or DEFAULT_PLAN)
        self.results = results if results is not None else []
        self.rerun_requests = []
        self.reruns_used = 0
        self.phase = None
        self.autonomy = "supervised"
        self.max_rounds = 1
        self.log = log or (lambda *a, **k: None)
        self.suggestions = []

    @property
    def bounds(self):
        return BOUNDS[self.autonomy]

    def reruns_left(self):
        return max(min(self.max_rounds, self.bounds["reruns"]) - self.reruns_used, 0)

    def summary(self):
        """Ce que l'agent « voit » de l'état courant."""
        return {
            "plant": {k: self.plant.get(k) for k in ("idp", "name", "dynamics", "reference", "steps", "dt", "noise")},
            "algorithms": self.plan["algorithms"], "epsilon": self.plan["epsilon"], "cost_fn": self.plan["cost_fn"],
            "vm": self.plan["vm"], "checkpoint": self.plan["checkpoint"], "seeds": self.plan["seeds"],
            "results": [{"algorithm": r["algorithm"], "cost": r["cost"]} for r in self.results],
            "reruns_left": self.reruns_left(), "autonomy": self.autonomy, "limits": self.bounds,
        }
