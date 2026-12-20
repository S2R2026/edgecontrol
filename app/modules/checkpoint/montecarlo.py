"""Monte-Carlo de l'Algorithme 3 (sans Flask) : utilisé par le calculateur et par tools/.

Le run r utilise la graine params.seed + r pour toutes les stratégies (nombres aléatoires communs),
ce qui permet des comparaisons appariées run par run.
"""
import math
from dataclasses import replace

from .executor import CheckpointedExecutor


class CounterTask:
    """Tâche abstraite de N unités (sert au Monte-Carlo de l'Algorithme 3)."""

    def __init__(self, units):
        self.units, self.k = units, 0

    @property
    def done(self):
        return self.k >= self.units

    def step(self):
        self.k += 1

    def remaining_units(self):
        return self.units - self.k

    def snapshot(self):
        return {"k": self.k}

    def restore(self, snap):
        self.k = snap["k"]


Z95 = 1.96  # quantile normal pour un intervalle de confiance à 95 %


def mean_ci(values):
    """(moyenne, écart-type, demi-largeur de l'IC à 95 %) ; écart-type et IC nuls si n < 2."""
    n = len(values)
    if n == 0:
        return None, None, None
    m = sum(values) / n
    if n < 2:
        return m, 0.0, 0.0
    sd = math.sqrt(sum((v - m) ** 2 for v in values) / (n - 1))
    return m, sd, Z95 * sd / math.sqrt(n)


def monte_carlo(units, params, runs=200):
    """Moyenne sur `runs` simulations ; les exécutions qui n'aboutissent pas sont comptées à part.

    Le run r utilise la graine params.seed + r pour toutes les stratégies (nombres aléatoires
    communs) : les comparaisons entre stratégies sont donc appariées run par run (voir paired_gain).
    """
    totals, keys, aborted = [], ("checkpoints", "failures", "rollbacks", "restarts", "lost_time", "checkpoint_time", "recovery_time"), 0
    agg = dict.fromkeys(keys, 0.0)
    times = {}  # run → temps simulé, pour les comparaisons appariées
    for r in range(runs):
        try:
            stats = CheckpointedExecutor(replace(params, seed=params.seed + r)).run(CounterTask(units))
        except RuntimeError:
            aborted += 1
            continue
        totals.append(stats["sim_time"])
        times[r] = stats["sim_time"]
        for k in keys:
            agg[k] += stats[k]
    n = len(totals)
    if n == 0:
        return {"mean_time": None, "std_time": None, "ci95": None, "runs": runs, "n": 0,
                "times": times, "aborted": aborted, **dict.fromkeys(keys)}
    m, sd, ci = mean_ci(totals)
    return {"mean_time": m, "std_time": sd, "ci95": ci, "runs": runs, "n": n, "times": times,
            "aborted": aborted, **{k: v / n for k, v in agg.items()}}


def paired_gain(reference, candidate):
    """Gain relatif (%) de `candidate` par rapport à `reference`, avec IC à 95 % apparié.

    Gain = (T_ref − T_cand) / moyenne(T_ref), calculé sur les runs communs aux deux stratégies.
    """
    common = sorted(set(reference["times"]) & set(candidate["times"]))
    if not common:
        return None
    diffs = [reference["times"][r] - candidate["times"][r] for r in common]
    ref_mean = sum(reference["times"][r] for r in common) / len(common)
    if ref_mean <= 0:
        return None
    d, _, ci = mean_ci(diffs)
    return {"gain_pct": 100 * d / ref_mean, "ci95_pct": 100 * ci / ref_mean, "n": len(common)}
