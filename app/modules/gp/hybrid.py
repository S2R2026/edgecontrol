"""Variantes de GP proposées (le GP de l'article, GPEngine, reste inchangé).

Trois améliorations, combinables, sont ajoutées par héritage :

  M — GP mémétique : une évolution différentielle (DE) règle périodiquement les constantes
      numériques des meilleures lois (GP cherche la structure, DE affine les coefficients) ;
  R — sélection d'opérateurs par apprentissage par renforcement : un bandit manchot (ε-greedy,
      valeurs mises à jour par moyenne exponentielle) choisit à chaque génération le profil
      d'opérateurs (équilibré, exploration, exploitation, perturbation des constantes et, si M est
      actif, recherche locale DE) ; la récompense combine la part des nouveaux individus meilleurs
      que la médiane précédente et l'amélioration relative du meilleur θ, ramenées au coût d'une
      génération ordinaire ;
  C — initialisation à base de cas (CBL) : la population initiale reçoit les lois et populations
      des plants les plus proches de la base de cas (voir casebase.py), le reste étant aléatoire.

Toutes les décisions utilisent le générateur aléatoire du moteur, et l'état propre aux variantes
(valeurs du bandit, compteurs) fait partie du snapshot : la reprise après panne reste exacte.
"""
import math
from dataclasses import asdict, dataclass, fields, replace

from app.modules.control_law.tree import Node
from . import operators as ops
from .config import GPConfig
from .engine import GPEngine
from .selection import SELECTIONS

VARIANTS = {
    "standard": dict(memetic=False, rl=False, cbl=False),
    "memetic": dict(memetic=True, rl=False, cbl=False),
    "cbl": dict(memetic=False, rl=False, cbl=True),
    "rl": dict(memetic=False, rl=True, cbl=False),
    "memetic_cbl": dict(memetic=True, rl=False, cbl=True),
    "memetic_rl": dict(memetic=True, rl=True, cbl=False),
    "cbl_rl": dict(memetic=False, rl=True, cbl=True),
    "hybrid": dict(memetic=True, rl=True, cbl=True),
}
VARIANT_LABELS = {
    "standard": "GP standard (article)", "memetic": "GP + métaheuristique (DE)", "cbl": "GP + CBL",
    "rl": "GP + RL", "memetic_cbl": "GP + DE + CBL", "memetic_rl": "GP + DE + RL", "cbl_rl": "GP + CBL + RL",
    "hybrid": "GP + DE + CBL + RL",
}
# Les constantes produites par M sont arrondies à la précision de sérialisation des lois (Node.to_dict,
# 6 décimales) : la loi restaurée depuis un checkpoint est alors identique bit à bit à la loi en mémoire.
PRECISION = 6

ACTIONS = ["balanced", "explore", "exploit", "constants", "local_search"]


@dataclass
class HybridConfig:
    memetic: bool = False
    rl: bool = False
    cbl: bool = False
    # M — recherche locale DE sur les constantes
    memetic_period: int = 5        # toutes les N générations (si R est inactif)
    memetic_elites: int = 3        # nombre de meilleures lois affinées
    memetic_budget: int = 60       # évaluations DE par loi
    memetic_F: float = 0.6
    memetic_CR: float = 0.9
    memetic_max_dim: int = 8       # lois à plus de 8 constantes ignorées
    # R — bandit d'opérateurs
    rl_epsilon: float = 0.15
    rl_alpha: float = 0.3
    rl_immigrants: float = 0.25    # part de la population renouvelée par l'action « explore »
    # C — initialisation à base de cas
    cbl_k: int = 3                 # cas les plus proches
    cbl_fraction: float = 0.5      # part maximale de la population initiale issue des cas

    @classmethod
    def from_variant(cls, variant="standard", **over):
        if variant not in VARIANTS:
            raise ValueError(f"Variante inconnue : {variant}")
        names = {f.name for f in fields(cls)}
        return cls(**{**VARIANTS[variant], **{k: v for k, v in over.items() if k in names}})

    def to_dict(self):
        return asdict(self)

    @property
    def name(self):
        for k, v in VARIANTS.items():
            if v == dict(memetic=self.memetic, rl=self.rl, cbl=self.cbl):
                return k
        return "custom"


def _consts(tree):
    return [n for n, _, _, _ in tree.walk() if n.op == "const"]


def perturb_constants(ind, rng, scale=0.2):
    """Opérateur de mutation des constantes : perturbation gaussienne relative de chaque constante."""
    tree = ind.copy()
    cs = _consts(tree)
    if not cs:
        return None
    for n in cs:
        n.value = round(float(n.value) * (1.0 + scale * rng.gauss(0, 1)) + 0.05 * rng.gauss(0, 1), PRECISION)
    return tree


class HybridGPEngine(GPEngine):
    """GP de l'article enrichi des variantes M, R et C (voir le module)."""

    def __init__(self, config: GPConfig, evaluator, variables, seed_trees=(), hybrid: HybridConfig = None):
        super().__init__(replace(config), evaluator, variables, seed_trees=seed_trees)
        self.hcfg = hybrid or HybridConfig()
        if self.hcfg.cbl:                                # au plus cbl_fraction de la population issue des cas
            self.seed_trees = self.seed_trees[: max(0, int(round(self.hcfg.cbl_fraction * config.pop_size)))]
        self.base_rates = (self.cfg.crossover_rate, self.cfg.mutation_rate, self.cfg.selection)
        self.actions = [a for a in ACTIONS if a != "local_search" or self.hcfg.memetic]
        self.q = {a: 0.0 for a in self.actions}
        self.n = {a: 0 for a in self.actions}
        self.action_log = []                             # action choisie à chaque génération
        self.local_search_evaluations = 0
        self.local_search_gains = 0
        self._ref_evals = None                           # évaluations d'une génération ordinaire

    # ------------------------------------------------------------ M : DE sur les constantes
    def _tune(self, idx):
        tree = self.population[idx]
        cs = _consts(tree)
        dim = len(cs)
        if dim == 0 or dim > self.hcfg.memetic_max_dim:
            return False
        x0 = [float(c.value) for c in cs]
        base_cost = self.costs[idx]
        h = self.hcfg
        npop = max(4, min(10, 2 * dim + 2))
        rng = self.rng

        def cost_of(x):
            t = tree.copy()
            for node, v in zip(_consts(t), x):
                node.value = round(v, PRECISION)
            self.local_search_evaluations += 1
            return self._eval(t), t

        pop = [x0] + [[v * (1 + 0.5 * rng.gauss(0, 1)) + 0.2 * rng.gauss(0, 1) for v in x0] for _ in range(npop - 1)]
        vals = [base_cost] + [cost_of(x)[0] for x in pop[1:]]
        budget = h.memetic_budget - (npop - 1)
        while budget > 0:
            for i in range(npop):
                if budget <= 0:
                    break
                a, b, c = rng.sample([j for j in range(npop) if j != i], 3)
                jr = rng.randrange(dim)
                trial = [pop[a][d] + h.memetic_F * (pop[b][d] - pop[c][d])
                         if (rng.random() < h.memetic_CR or d == jr) else pop[i][d] for d in range(dim)]
                tc, _ = cost_of(trial)
                budget -= 1
                if tc <= vals[i]:
                    pop[i], vals[i] = trial, tc
        k = min(range(npop), key=lambda i: vals[i])
        if vals[k] < base_cost and k != 0:
            t = tree.copy()
            for node, v in zip(_consts(t), pop[k]):
                node.value = round(v, PRECISION)
            self.population[idx], self.costs[idx] = t, vals[k]
            self.local_search_gains += 1
            return True
        return False

    def _local_search(self):
        for i in range(min(self.hcfg.memetic_elites, len(self.population))):
            self._tune(i)
        self._sort()

    # ------------------------------------------------------------ R : bandit d'opérateurs
    def _choose(self):
        untried = [a for a in self.actions if self.n[a] == 0]
        if untried:
            return untried[0]
        if self.rng.random() < self.hcfg.rl_epsilon:
            return self.rng.choice(self.actions)
        return max(self.actions, key=lambda a: (self.q[a], -self.actions.index(a)))

    def _reward(self, action, before, median_before, new_costs, evals):
        """Récompense = part des nouveaux individus meilleurs que la médiane précédente
        + 10 × amélioration relative du meilleur θ, ramenée au coût d'une génération ordinaire."""
        gain = max(0.0, (before - self.costs[0]) / max(before, 1e-12))
        success = (sum(c < median_before for c in new_costs) / len(new_costs)) if new_costs else 0.0
        ref = self._ref_evals or evals
        r = (success + 10.0 * gain) * min(1.0, ref / max(evals, 1))
        self.n[action] += 1
        self.q[action] += self.hcfg.rl_alpha * (r - self.q[action])

    # ------------------------------------------------------------ génération
    def _offspring(self, profile):
        n = self.cfg.pop_size
        select = SELECTIONS.get("tournament" if profile == "exploit" else self.base_rates[2])
        parents = select(self.population, self.costs, n // 2, self.rng)
        cross, mut = {"balanced": (self.base_rates[0], self.base_rates[1]), "explore": (0.5, 1.0),
                      "exploit": (0.9, 0.5), "constants": (0.9, 1.0)}.get(profile, self.base_rates[:2])
        offspring = []
        n_cross, n_mut = n // 4, n - n // 2 - n // 4
        while len(offspring) < n_cross:
            a, b = self.rng.sample(parents, 2) if len(parents) > 1 else (parents[0], parents[0])
            if self.rng.random() < cross:
                c1, c2 = ops.crossover(a, b, self.rng, self.cfg.max_depth)
            else:
                c1, c2 = ops.replicate(a), ops.replicate(b)
            offspring.extend([c1, c2])
        offspring = offspring[:n_cross]
        for _ in range(n_mut):
            p = self.rng.choice(parents)
            if self.rng.random() >= mut:
                offspring.append(ops.replicate(p))
                continue
            child = perturb_constants(p, self.rng) if profile == "constants" else None
            offspring.append(child or ops.mutate(p, self.rng, self.variables, self.cfg.max_depth))
        return offspring

    def step(self):
        if self.done:
            return self.history[-1]
        before, ev0 = self.costs[0], self.evaluations
        median_before = sorted(self.costs)[len(self.costs) // 2]
        action = self._choose() if self.hcfg.rl else "balanced"
        new_costs = []
        if action == "local_search":
            self._local_search()
            new_costs = [c for c in self.costs[: self.hcfg.memetic_elites]]
        else:
            n = self.cfg.pop_size
            offspring = self._offspring(action)
            survivors = self.population[: n - len(offspring)]
            survivor_costs = self.costs[: len(survivors)]
            keys = {t.key() for t in survivors}
            new = []
            for child in offspring:
                if child.key() in keys or not child.variables():
                    child = self._new_individual(keys)
                keys.add(child.key())
                new.append(child)
            if action == "explore":                       # immigrants aléatoires
                k = int(self.hcfg.rl_immigrants * len(new))
                for j in range(len(new) - k, len(new)):
                    keys.discard(new[j].key())
                    new[j] = self._new_individual(keys)
                    keys.add(new[j].key())
            self.population = survivors + new
            new_costs = [self._eval(t) for t in new]
            self.costs = survivor_costs + new_costs
            self._reevaluate_elite()
            self._sort()
            if self._ref_evals is None:
                self._ref_evals = self.evaluations - ev0
            if self.hcfg.memetic and not self.hcfg.rl and (self.generation + 1) % self.hcfg.memetic_period == 0:
                self._local_search()
        if self.hcfg.rl:
            self._reward(action, before, median_before, new_costs, self.evaluations - ev0)
        self.action_log.append(action)
        self.generation += 1
        return self._record()

    def initialize(self):
        super().initialize()
        if self.hcfg.memetic and not self.hcfg.rl:
            self._local_search()
            self.best_cost = float("inf")
            self.history.pop()
            self.stagnation = 0
            self._record()

    # ------------------------------------------------------------ checkpoint
    def snapshot(self):
        s = super().snapshot()
        s["hybrid"] = {"q": self.q, "n": self.n, "action_log": self.action_log, "ref_evals": self._ref_evals,
                       "ls_evals": self.local_search_evaluations, "ls_gains": self.local_search_gains}
        return s

    def restore(self, snap):
        super().restore(snap)
        h = snap.get("hybrid") or {}
        self.q = {a: float(h.get("q", {}).get(a, 0.0)) for a in self.actions}
        self.n = {a: int(h.get("n", {}).get(a, 0)) for a in self.actions}
        self.action_log = list(h.get("action_log", []))
        self.local_search_evaluations = h.get("ls_evals", 0)
        self.local_search_gains = h.get("ls_gains", 0)
        self._ref_evals = h.get("ref_evals")

    def summary(self):
        return {"variant": self.hcfg.name, "actions": {a: self.action_log.count(a) for a in self.actions},
                "q": {a: round(v, 4) for a, v in self.q.items()},
                "local_search_evaluations": self.local_search_evaluations,
                "local_search_improvements": self.local_search_gains, "seeded": len(self.seed_trees)}


def make_engine(config: GPConfig, evaluator, variables, seed_trees=(), variant="standard", **hybrid_params):
    """GPEngine (variante « standard », strictement le GP de l'article) ou HybridGPEngine."""
    if variant in (None, "", "standard"):
        return GPEngine(config, evaluator, variables, seed_trees=seed_trees)
    return HybridGPEngine(config, evaluator, variables, seed_trees=seed_trees,
                          hybrid=HybridConfig.from_variant(variant, **hybrid_params))
