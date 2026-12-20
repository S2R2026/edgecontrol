"""Base de cas pour l'initialisation à base de cas (CBL) de GP.

Un cas = un plant déjà traité : type de dynamique, paramètres identifiés, meilleure loi, son θ et
les meilleurs individus de sa population finale. Dans l'architecture, la base de cas est stockée
dans la SVM. Pour un nouveau plant (ou un plant dont la dynamique a changé), on retrouve les k cas
les plus proches et on injecte leurs lois dans la population initiale de GP.

Distance entre deux plants de même type : moyenne quadratique des écarts logarithmiques des
paramètres, d = sqrt(mean((ln p_i − ln q_i)²)) ; elle ne dépend pas des unités et vaut 0,69 quand
chaque paramètre est doublé.
"""
import json
import math

from app.modules.control_law.tree import Node


def plant_distance(p, q):
    keys = [k for k in p if k in q and isinstance(p[k], (int, float)) and isinstance(q[k], (int, float))]
    if not keys:
        return float("inf")
    s = 0.0
    for k in keys:
        a, b = abs(float(p[k])) + 1e-9, abs(float(q[k])) + 1e-9
        s += (math.log(a) - math.log(b)) ** 2
    return math.sqrt(s / len(keys))


class CaseBase:
    def __init__(self, cases=None):
        self.cases = list(cases or [])

    def add(self, kind, params, law, theta, population=(), label=""):
        self.cases.append({"kind": kind, "params": dict(params), "law": law if isinstance(law, dict) else law.to_dict(),
                           "theta": float(theta), "population": [t if isinstance(t, dict) else t.to_dict() for t in population],
                           "label": label})

    def add_from_engine(self, kind, params, engine, keep=10, label=""):
        self.add(kind, params, engine.best, engine.best_cost, engine.population[:keep], label)

    def nearest(self, kind, params, k=3, exclude_label=None):
        cands = [(plant_distance(params, c["params"]), i) for i, c in enumerate(self.cases)
                 if c["kind"] == kind and c.get("label") != exclude_label]
        cands.sort()
        return [(d, self.cases[i]) for d, i in cands[:k]]

    def seeds(self, kind, params, k=3, n_max=20, exclude_label=None):
        """Lois des k cas les plus proches : d'abord leurs meilleures lois, puis leurs populations
        (individus de même rang alternés entre cas), sans doublon, au plus n_max arbres."""
        near = self.nearest(kind, params, k, exclude_label)
        out, keys = [], set()

        def push(d):
            t = Node.from_dict(d)
            if t.key() not in keys and len(out) < n_max:
                keys.add(t.key())
                out.append(t)
        for _, c in near:
            push(c["law"])
        depth = max((len(c["population"]) for _, c in near), default=0)
        for r in range(depth):
            for _, c in near:
                if r < len(c["population"]):
                    push(c["population"][r])
        return out, [{"distance": round(d, 4), "label": c.get("label"), "theta": c["theta"]} for d, c in near]

    def to_json(self):
        return json.dumps({"cases": self.cases})

    @classmethod
    def from_json(cls, text):
        return cls(json.loads(text)["cases"])

    def __len__(self):
        return len(self.cases)
