"""Contrat commun des algorithmes et description de leurs paramètres."""
import copy
import random
from dataclasses import asdict, dataclass, field

from app.core.registry import Registry
from app.modules.control_law import Node

ALGORITHMS = Registry("algorithme")

#: Sources d'algorithmes dynamiques (ex. algorithmes créés par les utilisateurs).
#: Clé = préfixe (« user » pour « user:12 ») ; valeur = objet avec
#:   resolve(ident, owner_id) -> classe Algorithm   (PermissionError / KeyError sinon)
#:   list(owner_id) -> [(nom complet, classe)]
RESOLVERS = Registry("source d'algorithmes")


def resolve(name, owner_id=None):
    """Classe d'algorithme pour `name` : intégré (« gp ») ou dynamique (« user:12 »)."""
    if ":" in str(name):
        prefix, _, ident = str(name).partition(":")
        return RESOLVERS.get(prefix).resolve(ident, owner_id)
    return ALGORITHMS.get(name)


def available_for(owner_id):
    """{nom: classe} : algorithmes intégrés + ceux des sources dynamiques visibles par l'utilisateur."""
    out = dict(ALGORITHMS.items())
    for _, source in RESOLVERS.items():
        try:
            out.update(dict(source.list(owner_id)))
        except Exception:  # noqa: BLE001 — une source indisponible ne masque pas les autres
            pass
    return out


@dataclass
class Param:
    name: str
    kind: str                 # int | float | bool | choice
    default: object
    min: float = None
    max: float = None
    choices: list = field(default_factory=list)
    help: str = ""

    def coerce(self, raw):
        if raw is None or raw == "":
            return self.default
        if self.kind == "bool":
            return raw in (True, "on", "1", "true", "True", 1)
        if self.kind == "choice":
            if raw not in self.choices:
                raise ValueError(f"{self.name} : valeur '{raw}' non autorisée")
            return raw
        v = int(float(raw)) if self.kind == "int" else float(raw)
        if self.min is not None and v < self.min:
            v = type(v)(self.min)
        if self.max is not None and v > self.max:
            v = type(v)(self.max)
        return v

    def to_dict(self):
        return asdict(self)


class Algorithm:
    """Contrat. `evaluator(tree, seed) -> θ` ; `variables` = feuilles autorisées ;
    `seed_trees` = lois connues (modèle hérité, propositions d'un agent) ;
    `context` = services optionnels (ex. client LLM)."""

    label = ""
    description = ""
    family = ""                # « symbolique », « PID », « LLM », « référence »
    params = []

    def __init__(self, params, evaluator, variables, seed_trees=(), context=None):
        self.cfg = self.coerce_params(params)
        self.evaluator = evaluator
        self.variables = list(variables)
        self.seed_trees = [t.copy() for t in seed_trees]
        self.context = context or {}
        self.rng = random.Random(self.cfg.get("seed", 42))
        self.generation = 0
        self.history = []
        self.best, self.best_cost = None, float("inf")
        self.stagnation = 0
        self.stop_reason = None
        self.evaluations = 0
        self.started = False

    # ---------------------------------------------------------------- paramètres
    @classmethod
    def coerce_params(cls, raw):
        raw = raw or {}
        return {p.name: p.coerce(raw.get(p.name)) for p in cls.params}

    @classmethod
    def describe(cls):
        return {"label": cls.label, "description": cls.description, "family": cls.family,
                "params": [p.to_dict() for p in cls.params]}

    # ---------------------------------------------------------------- outils communs
    def evaluate(self, tree):
        self.evaluations += 1
        return float(self.evaluator(tree, self.rng.randrange(1 << 30)))

    def max_units(self):
        return int(self.cfg.get("iterations", self.cfg.get("max_generations", 30))) + 1

    def remaining_units(self):
        return max(self.max_units() - self.generation - (1 if self.started else 0), 0)

    def record(self, costs, laws_by_cost=None):
        """Met à jour meilleur / historique / critères d'arrêt ; `costs` = coûts de la population."""
        tol = self.cfg.get("stagnation_tol", 1e-4)
        current = min(costs) if costs else float("inf")
        if self.best is None or self.best_cost - current > tol * max(abs(self.best_cost), 1e-12):
            self.stagnation = 0
        else:
            self.stagnation += 1
        if laws_by_cost is not None and current <= self.best_cost:
            self.best, self.best_cost = laws_by_cost.copy(), current
        finite = [c for c in costs if c < 1e6]
        entry = {"generation": self.generation, "best": self.best_cost,
                 "mean": sum(finite) / len(finite) if finite else None, "best_law": str(self.best)}
        self.history.append(entry)
        if self.best_cost <= self.cfg.get("target_cost", 1e-4):
            self.stop_reason = "θ ≈ 0 atteint"
        elif self.stagnation >= self.cfg.get("stagnation_generations", 8):
            self.stop_reason = f"stagnation ({self.stagnation} itérations sans amélioration)"
        elif self.generation >= self.max_units() - 1:
            self.stop_reason = "nombre maximal d'itérations"
        return entry

    @property
    def done(self):
        return self.stop_reason is not None

    def advance(self):
        """Une unité de travail : initialisation puis itérations."""
        if not self.started:
            self.started = True
            self.initialize()
        else:
            self.generation += 1
            self.step()
        return self.history[-1]

    def run(self, on_unit=None):
        while not self.done:
            entry = self.advance()
            if on_unit:
                on_unit(entry)
        return self.best, self.best_cost

    # ---------------------------------------------------------------- à implémenter
    def initialize(self):
        raise NotImplementedError

    def step(self):
        raise NotImplementedError

    def state(self):
        """État propre à l'algorithme (JSON)."""
        return {}

    def load_state(self, s):
        pass

    # ---------------------------------------------------------------- checkpoint
    def snapshot(self):
        v, internal, gauss = self.rng.getstate()
        return {"generation": self.generation, "history": self.history, "started": self.started,
                "best": self.best.to_dict() if self.best else None, "best_cost": self.best_cost,
                "stagnation": self.stagnation, "stop_reason": self.stop_reason,
                "evaluations": self.evaluations, "rng": [v, list(internal), gauss],
                "algo": copy.deepcopy(self.state()) if self.started else {}}

    def restore(self, snap):
        self.generation = snap["generation"]
        self.history = list(snap["history"])
        self.started = snap["started"]
        self.best = Node.from_dict(snap["best"]) if snap["best"] else None
        self.best_cost = snap["best_cost"]
        self.stagnation = snap["stagnation"]
        self.stop_reason = snap["stop_reason"]
        self.evaluations = snap["evaluations"]
        v, internal, gauss = snap["rng"]
        self.rng.setstate((v, tuple(internal), gauss))
        if self.started:
            self.load_state(copy.deepcopy(snap["algo"]))


COMMON_STOP = [
    Param("stagnation_generations", "int", 8, 1, 500, help="arrêt après N itérations sans amélioration"),
    Param("target_cost", "float", 1e-4, 0, 1e6, help="arrêt si θ ≤ cette valeur"),
    Param("seed", "int", 42, 0, 10 ** 9, help="graine (reproductibilité)"),
]
