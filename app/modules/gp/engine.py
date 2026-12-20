"""Boucle de programmation génétique — Algorithme 1.

    1. Population initiale (Algorithme 2) : compositions aléatoires valides,
       profondeurs variées (ramped half-and-half), doublons rejetés,
       pré-évaluation (rejet des lois constantes).
    2. Évaluation : θ de chaque individu ; les 5 meilleurs ré-évalués 5 fois (moyenne).
       Sélection roulette de p_size/2 parents,
       croisement → p_size/4 enfants, mutation → p_size/4 enfants,
       remplacement des p_size/2 pires ; la meilleure moitié est répliquée.
    3. Arrêt : θ ≈ 0 ou stagnation du meilleur θ sur plusieurs générations.

Le moteur est déterministe pour une graine donnée et sait produire un
snapshot JSON de son état complet (population, coûts, RNG) : c'est ce que
le module checkpoint sauvegarde en SVM et restaure après une panne de CVM.
"""
import random

from app.modules.control_law.tree import Node, random_tree
from . import operators as ops
from .config import GPConfig
from .selection import SELECTIONS


class GPEngine:
    def __init__(self, config: GPConfig, evaluator, variables, seed_trees=()):
        """evaluator(tree: Node, seed: int) -> θ ; variables : feuilles autorisées."""
        self.cfg = config
        self.evaluator = evaluator
        self.variables = list(variables)
        self.seed_trees = [t.copy() for t in seed_trees]
        self.rng = random.Random(config.seed)
        self.population, self.costs = [], []
        self.generation = 0
        self.history = []          # [{generation, best, mean, best_law}]
        self.best, self.best_cost = None, float("inf")
        self.stagnation = 0
        self.stop_reason = None
        self.evaluations = 0

    # ------------------------------------------------------------ évaluation
    def _eval(self, tree):
        self.evaluations += 1
        return float(self.evaluator(tree, self.rng.randrange(1 << 30)))

    def _reevaluate_elite(self):
        order = sorted(range(len(self.population)), key=lambda i: self.costs[i])
        for i in order[: self.cfg.elite_reeval]:
            vals = [self._eval(self.population[i]) for _ in range(self.cfg.reeval_times)]
            self.costs[i] = sum(vals) / len(vals)

    def _sort(self):
        pairs = sorted(zip(self.costs, range(len(self.population))))
        self.population = [self.population[i] for _, i in pairs]
        self.costs = [c for c, _ in pairs]

    # ------------------------------------------------------------ étape 1
    def _new_individual(self, keys):
        for _ in range(50):
            depth = self.rng.randint(2, self.cfg.init_depth)
            method = self.rng.choice(("grow", "full"))
            t = random_tree(self.rng, self.variables, depth, method)
            if t.key() not in keys and t.variables():  # pré-évaluation : pas de loi constante
                return t
        return t

    def initialize(self):
        keys, pop = set(), []
        for t in self.seed_trees:  # modèle d'apprentissage hérité d'un plant similaire
            if t.key() not in keys:
                keys.add(t.key())
                pop.append(t)
        while len(pop) < self.cfg.pop_size:
            t = self._new_individual(keys)
            keys.add(t.key())
            pop.append(t)
        self.population = pop
        self.costs = [self._eval(t) for t in pop]
        self._reevaluate_elite()
        self._sort()
        self._record()

    # ------------------------------------------------------------ étape 2
    def step(self):
        if self.done:
            return self.history[-1]
        n = self.cfg.pop_size
        select = SELECTIONS.get(self.cfg.selection)
        parents = select(self.population, self.costs, n // 2, self.rng)

        offspring = []
        n_cross, n_mut = n // 4, n - n // 2 - n // 4
        while len(offspring) < n_cross:
            a, b = self.rng.sample(parents, 2) if len(parents) > 1 else (parents[0], parents[0])
            if self.rng.random() < self.cfg.crossover_rate:
                c1, c2 = ops.crossover(a, b, self.rng, self.cfg.max_depth)
            else:
                c1, c2 = ops.replicate(a), ops.replicate(b)
            offspring.extend([c1, c2])
        offspring = offspring[:n_cross]
        for _ in range(n_mut):
            p = self.rng.choice(parents)
            offspring.append(ops.mutate(p, self.rng, self.variables, self.cfg.max_depth)
                             if self.rng.random() < self.cfg.mutation_rate else ops.replicate(p))

        # réplication de la meilleure moitié, remplacement de la pire moitié
        survivors = self.population[: n - len(offspring)]
        survivor_costs = self.costs[: len(survivors)]
        keys = {t.key() for t in survivors}
        new = []
        for child in offspring:
            if child.key() in keys or not child.variables():
                child = self._new_individual(keys)  # doublon rejeté
            keys.add(child.key())
            new.append(child)

        self.population = survivors + new
        self.costs = survivor_costs + [self._eval(t) for t in new]
        self._reevaluate_elite()
        self._sort()
        self.generation += 1
        return self._record()

    # ------------------------------------------------------------ étape 3
    def _record(self):
        best_cost = self.costs[0]
        if self.best_cost - best_cost > self.cfg.stagnation_tol * max(abs(self.best_cost), 1e-12) \
                or self.best is None:
            self.stagnation = 0
        else:
            self.stagnation += 1
        if best_cost <= self.best_cost:
            self.best, self.best_cost = self.population[0].copy(), best_cost

        finite = [c for c in self.costs if c < 1e6]
        entry = {
            "generation": self.generation,
            "best": self.best_cost,
            "mean": sum(finite) / len(finite) if finite else None,
            "best_law": str(self.best),
        }
        self.history.append(entry)

        if self.best_cost <= self.cfg.target_cost:
            self.stop_reason = "θ ≈ 0 atteint"
        elif self.stagnation >= self.cfg.stagnation_generations:
            self.stop_reason = f"stagnation ({self.stagnation} générations sans amélioration)"
        elif self.generation >= self.cfg.max_generations:
            self.stop_reason = "nombre maximal de générations"
        return entry

    @property
    def done(self):
        return self.stop_reason is not None

    def run(self, on_generation=None):
        if not self.population:
            self.initialize()
            if on_generation:
                on_generation(self.history[-1])
        while not self.done:
            entry = self.step()
            if on_generation:
                on_generation(entry)
        return self.best, self.best_cost

    # ------------------------------------------------------------ checkpoint
    def snapshot(self):
        v, internal, gauss = self.rng.getstate()
        return {
            "generation": self.generation,
            "population": [t.to_dict() for t in self.population],
            "costs": self.costs,
            "history": self.history,
            "best": self.best.to_dict() if self.best else None,
            "best_cost": self.best_cost,
            "stagnation": self.stagnation,
            "stop_reason": self.stop_reason,
            "evaluations": self.evaluations,
            "rng": [v, list(internal), gauss],
        }

    def restore(self, snap):
        self.generation = snap["generation"]
        self.population = [Node.from_dict(d) for d in snap["population"]]
        self.costs = list(snap["costs"])
        self.history = list(snap["history"])
        self.best = Node.from_dict(snap["best"]) if snap["best"] else None
        self.best_cost = snap["best_cost"]
        self.stagnation = snap["stagnation"]
        self.stop_reason = snap["stop_reason"]
        self.evaluations = snap.get("evaluations", 0)
        v, internal, gauss = snap["rng"]
        self.rng.setstate((v, tuple(internal), gauss))
