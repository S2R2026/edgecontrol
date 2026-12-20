"""Algorithmes fournis. Chaque classe est autonome ; en ajouter un = une classe de plus."""
import json
import math

from app.modules.control_law import Node, ParseError, parse, pid_tree, random_tree, to_expression
from app.modules.gp import GPConfig, GPEngine, HybridConfig, HybridGPEngine
from app.modules.gp.hybrid import VARIANTS
from app.modules.gp import operators as gp_ops
from .base import ALGORITHMS, COMMON_STOP, Algorithm, Param


# ======================================================================== GP
@ALGORITHMS.register("gp")
class GeneticProgramming(Algorithm):
    label = "Programmation génétique (article)"
    family = "symbolique"
    description = ("Algorithme 1 de l'article : arbres d'expression, roulette, croisement, mutation, "
                   "ré-évaluation des 5 meilleurs. Découvre la forme de la loi.")
    params = [
        Param("pop_size", "int", 40, 8, 1000, help="taille de population"),
        Param("max_generations", "int", 30, 1, 1000),
        Param("init_depth", "int", 4, 2, 10),
        Param("max_depth", "int", 7, 2, 15),
        Param("crossover_rate", "float", 0.9, 0, 1),
        Param("mutation_rate", "float", 0.9, 0, 1),
        Param("selection", "choice", "roulette", choices=["roulette", "tournament"]),
        Param("pid_terms", "bool", False, help="ajouter ∫e et de/dt aux feuilles"),
    ] + COMMON_STOP

    def __init__(self, params, evaluator, variables, seed_trees=(), context=None):
        super().__init__(params, evaluator, variables, seed_trees, context)
        if self.cfg["pid_terms"]:
            self.variables = sorted(set(self.variables) | {"ie", "de"})
        gp_cfg = GPConfig.from_dict({k: v for k, v in self.cfg.items() if k in GPConfig.__dataclass_fields__})
        self.engine = GPEngine(gp_cfg, evaluator, self.variables, seed_trees=self.seed_trees)

    def max_units(self):
        return self.cfg["max_generations"] + 1

    def _sync(self):
        e = self.engine
        self.generation, self.history = e.generation, e.history
        self.best, self.best_cost, self.stop_reason = e.best, e.best_cost, e.stop_reason
        self.evaluations, self.stagnation = e.evaluations, e.stagnation

    def advance(self):
        if not self.started:
            self.started = True
            self.engine.initialize()
        else:
            self.engine.step()
        self._sync()
        return self.history[-1]

    def snapshot(self):
        return {"started": self.started, "engine": self.engine.snapshot()}

    def restore(self, snap):
        self.started = snap["started"]
        if self.started:
            self.engine.restore(snap["engine"])
            self._sync()
            return
        # retour à l'état initial (restart) : moteur neuf, même graine
        self.engine = GPEngine(self.engine.cfg, self.evaluator, self.variables, seed_trees=self.seed_trees)
        self.generation, self.history, self.best = 0, [], None
        self.best_cost, self.stop_reason, self.stagnation, self.evaluations = float("inf"), None, 0, 0


@ALGORITHMS.register("gp_hybrid")
class GeneticProgrammingHybrid(GeneticProgramming):
    label = "GP hybride (variantes proposées)"
    family = "symbolique"
    description = ("GP de l'article enrichi, au choix : métaheuristique DE sur les constantes (GP mémétique), "
                   "sélection des opérateurs par apprentissage par renforcement (bandit), initialisation à base "
                   "de cas (lois des plants les plus proches). Le GP standard reste disponible inchangé.")
    params = GeneticProgramming.params + [
        Param("variant", "choice", "hybrid", choices=list(VARIANTS), help="combinaison de variantes"),
        Param("memetic_period", "int", 5, 1, 50, help="DE toutes les N générations"),
        Param("memetic_elites", "int", 3, 1, 20, help="lois affinées par DE"),
        Param("memetic_budget", "int", 60, 10, 1000, help="évaluations DE par loi"),
        Param("rl_epsilon", "float", 0.15, 0, 1, help="exploration du bandit"),
        Param("cbl_k", "int", 3, 1, 10, help="cas les plus proches"),
        Param("cbl_fraction", "float", 0.5, 0, 1, help="part de la population issue des cas"),
    ]

    def __init__(self, params, evaluator, variables, seed_trees=(), context=None):
        Algorithm.__init__(self, params, evaluator, variables, seed_trees, context)
        if self.cfg["pid_terms"]:
            self.variables = sorted(set(self.variables) | {"ie", "de"})
        self.hcfg = HybridConfig.from_variant(self.cfg["variant"], **self.cfg)
        if self.hcfg.cbl and (context or {}).get("plant") is not None:
            self.seed_trees = self.seed_trees + self._cases(context["plant"])
        gp_cfg = GPConfig.from_dict({k: v for k, v in self.cfg.items() if k in GPConfig.__dataclass_fields__})
        self.engine = HybridGPEngine(gp_cfg, evaluator, self.variables, seed_trees=self.seed_trees, hybrid=self.hcfg)

    def _cases(self, plant):
        try:
            from app.modules.plants import repository as plants_repo
            params = json.loads(plant["params"]) if plant["params"] else {}
            rows = plants_repo.find_similar_models(plant["dynamics"], params, k=self.hcfg.cbl_k,
                                                   exclude_id=plant["id"])
            return [Node.from_dict(json.loads(r["learning_model"])) for _, r in rows]
        except Exception:  # noqa: BLE001 — sans base de cas, GP démarre au hasard
            return []

    def restore(self, snap):
        self.started = snap["started"]
        if self.started:
            self.engine.restore(snap["engine"])
            self._sync()
            return
        self.engine = HybridGPEngine(self.engine.cfg, self.evaluator, self.variables, seed_trees=self.seed_trees,
                                     hybrid=self.hcfg)
        self.generation, self.history, self.best = 0, [], None
        self.best_cost, self.stop_reason, self.stagnation, self.evaluations = float("inf"), None, 0, 0


# ======================================================================== PID (base vectorielle)
PID_BOUNDS = [
    Param("kp_max", "float", 20.0, 0.1, 1000, help="borne de Kp"),
    Param("ki_max", "float", 10.0, 0, 1000, help="borne de Ki"),
    Param("kd_max", "float", 5.0, 0, 1000, help="borne de Kd"),
]


class _PIDVector(Algorithm):
    family = "PID"

    def _bounds(self):
        return [(0.0, self.cfg["kp_max"]), (0.0, self.cfg["ki_max"]), (0.0, self.cfg["kd_max"])]

    def _clip(self, x):
        return [min(max(v, lo), hi) for v, (lo, hi) in zip(x, self._bounds())]

    def _rand_vec(self):
        return [self.rng.uniform(lo, hi) for lo, hi in self._bounds()]

    def _cost(self, x):
        return self.evaluate(pid_tree(*x))

    def _seed_vectors(self):
        """Récupère des gains depuis des lois graines de forme PID (si possible)."""
        out = []
        for t in self.seed_trees:
            try:
                f = t.compile()
                kp = f({"e": 1.0, "ie": 0.0, "de": 0.0}) - f({"e": 0.0, "ie": 0.0, "de": 0.0})
                ki = f({"e": 0.0, "ie": 1.0, "de": 0.0}) - f({"e": 0.0, "ie": 0.0, "de": 0.0})
                kd = f({"e": 0.0, "ie": 0.0, "de": 1.0}) - f({"e": 0.0, "ie": 0.0, "de": 0.0})
                if all(math.isfinite(v) for v in (kp, ki, kd)):
                    out.append(self._clip([kp, ki, kd]))
            except Exception:  # noqa: BLE001 — une graine non-PID est simplement ignorée
                pass
        return out

    def _publish(self):
        i = min(range(len(self.costs)), key=lambda j: self.costs[j])
        return self.record(self.costs, pid_tree(*self.pop[i]) if self.costs[i] <= self.best_cost else None)

    def state(self):
        return {"pop": self.pop, "costs": self.costs}

    def load_state(self, s):
        self.pop, self.costs = s["pop"], s["costs"]


@ALGORITHMS.register("pid_de")
class PIDDifferentialEvolution(_PIDVector):
    label = "PID — évolution différentielle"
    description = ("Cherche les gains (Kp, Ki, Kd) d'un PID par évolution différentielle DE/rand/1/bin. "
                   "Rapide et robuste quand la forme PID suffit.")
    params = [
        Param("pop_size", "int", 20, 6, 500),
        Param("iterations", "int", 30, 1, 1000),
        Param("F", "float", 0.7, 0.1, 2.0, help="facteur de mutation différentielle"),
        Param("CR", "float", 0.9, 0, 1, help="taux de croisement"),
    ] + PID_BOUNDS + COMMON_STOP

    def initialize(self):
        n = self.cfg["pop_size"]
        self.pop = (self._seed_vectors() + [self._rand_vec() for _ in range(n)])[:n]
        self.costs = [self._cost(x) for x in self.pop]
        self._publish()

    def step(self):
        n, F, CR = len(self.pop), self.cfg["F"], self.cfg["CR"]
        for i in range(n):
            a, b, c = self.rng.sample([j for j in range(n) if j != i], 3)
            mutant = [self.pop[a][d] + F * (self.pop[b][d] - self.pop[c][d]) for d in range(3)]
            jr = self.rng.randrange(3)
            trial = self._clip([mutant[d] if (self.rng.random() < CR or d == jr) else self.pop[i][d] for d in range(3)])
            ct = self._cost(trial)
            if ct <= self.costs[i]:
                self.pop[i], self.costs[i] = trial, ct
        self._publish()


@ALGORITHMS.register("pid_pso")
class PIDParticleSwarm(_PIDVector):
    label = "PID — essaim particulaire"
    description = "Optimise (Kp, Ki, Kd) par essaim de particules (PSO) : inertie w, attraction c1/c2."
    params = [
        Param("pop_size", "int", 20, 4, 500, help="nombre de particules"),
        Param("iterations", "int", 30, 1, 1000),
        Param("w", "float", 0.7, 0, 1.5, help="inertie"),
        Param("c1", "float", 1.5, 0, 4, help="attraction vers le meilleur personnel"),
        Param("c2", "float", 1.5, 0, 4, help="attraction vers le meilleur global"),
    ] + PID_BOUNDS + COMMON_STOP

    def initialize(self):
        n = self.cfg["pop_size"]
        self.pop = (self._seed_vectors() + [self._rand_vec() for _ in range(n)])[:n]
        self.vel = [[0.0, 0.0, 0.0] for _ in range(n)]
        self.costs = [self._cost(x) for x in self.pop]
        self.pbest, self.pbest_cost = [list(x) for x in self.pop], list(self.costs)
        self._publish()

    def step(self):
        g = min(range(len(self.pbest)), key=lambda j: self.pbest_cost[j])
        gbest = self.pbest[g]
        w, c1, c2 = self.cfg["w"], self.cfg["c1"], self.cfg["c2"]
        for i, x in enumerate(self.pop):
            self.vel[i] = [w * v + c1 * self.rng.random() * (pb - xi) + c2 * self.rng.random() * (gb - xi)
                           for v, xi, pb, gb in zip(self.vel[i], x, self.pbest[i], gbest)]
            self.pop[i] = self._clip([xi + v for xi, v in zip(x, self.vel[i])])
            self.costs[i] = self._cost(self.pop[i])
            if self.costs[i] < self.pbest_cost[i]:
                self.pbest[i], self.pbest_cost[i] = list(self.pop[i]), self.costs[i]
        self._publish()

    def state(self):
        return {"pop": self.pop, "costs": self.costs, "vel": self.vel, "pbest": self.pbest, "pbest_cost": self.pbest_cost}

    def load_state(self, s):
        self.pop, self.costs, self.vel = s["pop"], s["costs"], s["vel"]
        self.pbest, self.pbest_cost = s["pbest"], s["pbest_cost"]


# ======================================================================== référence
@ALGORITHMS.register("random_search")
class RandomSearch(Algorithm):
    label = "Recherche aléatoire (référence)"
    family = "référence"
    description = "Tire des arbres au hasard et garde le meilleur. Sert de point de comparaison."
    params = [
        Param("batch", "int", 30, 1, 1000, help="lois tirées par itération"),
        Param("iterations", "int", 20, 1, 1000),
        Param("max_depth", "int", 5, 2, 12),
        Param("pid_terms", "bool", True),
    ] + COMMON_STOP

    def _batch(self):
        vars_ = self.variables + (["ie", "de"] if self.cfg["pid_terms"] else [])
        trees = [random_tree(self.rng, vars_, self.rng.randint(2, self.cfg["max_depth"]),
                             self.rng.choice(("grow", "full"))) for _ in range(self.cfg["batch"])]
        costs = [self.evaluate(t) for t in trees]
        i = min(range(len(costs)), key=lambda j: costs[j])
        self.record(costs, trees[i] if costs[i] <= self.best_cost else None)

    def initialize(self):
        for t in self.seed_trees:
            c = self.evaluate(t)
            if c < self.best_cost:
                self.best, self.best_cost = t.copy(), c
        self._batch()

    def step(self):
        self._batch()


# ======================================================================== guidée par LLM
@ALGORITHMS.register("llm_search")
class LLMGuidedSearch(Algorithm):
    label = "Recherche guidée par LLM"
    family = "LLM"
    description = ("À chaque itération, le LLM choisi propose des lois candidates à partir des meilleures "
                   "lois et de leurs coûts ; elles sont simulées et classées. Si la réponse est invalide, "
                   "des mutations GP prennent le relais.")
    params = [
        Param("candidates", "int", 6, 1, 30, help="lois demandées au LLM par itération"),
        Param("iterations", "int", 10, 1, 200),
        Param("keep", "int", 8, 2, 50, help="élite conservée et montrée au LLM"),
    ] + COMMON_STOP

    SYSTEM = ("You are a control engineer. Propose control laws sigma = C(...) for a plant. "
              "Allowed variables: {vars}. Allowed functions: sin cos exp log tan, operators + - * /. "
              "Lower cost is better. Reply ONLY with JSON: {{\"laws\": [\"expr\", ...]}}.")

    def _ask(self):
        llm = self.context.get("llm")
        vars_ = self.variables + ["ie", "de"]
        payload = {"task": "propose_laws", "n": self.cfg["candidates"], "variables": vars_,
                   "plant": self.context.get("plant_summary", {}),
                   "best": [{"expr": to_expression(t), "cost": round(c, 6)} for t, c in self.elite]}
        laws, errors = [], 0
        if llm is not None:
            try:
                reply = llm.complete_json(self.SYSTEM.format(vars=", ".join(vars_)), json.dumps(payload),
                                          seed=self.rng.randrange(1 << 30))
                for text in (reply or {}).get("laws", [])[: self.cfg["candidates"]]:
                    try:
                        laws.append(parse(str(text)))
                    except ParseError:
                        errors += 1
            except Exception as e:  # noqa: BLE001
                if self.context.get("log"):
                    self.context["log"]("llm", f"échec LLM : {e}")
        while len(laws) < self.cfg["candidates"]:      # repli : mutations GP
            base = self.rng.choice(self.elite)[0] if self.elite else random_tree(self.rng, vars_, 3)
            laws.append(gp_ops.mutate(base, self.rng, vars_, 7))
        self.llm_rejected = getattr(self, "llm_rejected", 0) + errors
        return laws

    def _merge(self, trees):
        scored = self.elite + [(t, self.evaluate(t)) for t in trees]
        seen, out = set(), []
        for t, c in sorted(scored, key=lambda x: x[1]):
            if t.key() not in seen:
                seen.add(t.key())
                out.append((t, c))
        self.elite = out[: self.cfg["keep"]]
        self.record([c for _, c in scored], self.elite[0][0] if self.elite[0][1] <= self.best_cost else None)

    def initialize(self):
        self.elite = []
        seeds = self.seed_trees or [pid_tree(1.0, 0.1, 0.05), parse("e")]
        self._merge(seeds + self._ask())

    def step(self):
        self._merge(self._ask())

    def state(self):
        return {"elite": [[t.to_dict(), c] for t, c in self.elite]}

    def load_state(self, s):
        self.elite = [(Node.from_dict(d), c) for d, c in s["elite"]]
