"""Méthodes de sélection (registre extensible).

Roulette pondérée (figure 5, équation 7) : Pi = fi / Σ fj.
Le problème étant une MINIMISATION de θ, la « largeur de secteur » est
fi = 1 / (1 + θi) : plus le coût est faible, plus le secteur est large.
L'espérance du nombre de descendants est λ·Pi = fi / f_moy (équation 7a).
"""
from app.core.registry import Registry

SELECTIONS = Registry("sélection")


def fitness_from_cost(cost):
    return 1.0 / (1.0 + max(cost, 0.0))


@SELECTIONS.register("roulette")
def roulette_wheel(population, costs, n, rng):
    weights = [fitness_from_cost(c) for c in costs]
    total = sum(weights)
    chosen = []
    for _ in range(n):
        r = rng.uniform(0, total)       # « on lance la bille »
        acc = 0.0
        for ind, w in zip(population, weights):
            acc += w
            if acc >= r:
                chosen.append(ind)
                break
        else:
            chosen.append(population[-1])
    return chosen


@SELECTIONS.register("tournament")
def tournament(population, costs, n, rng, k=3):
    idx = range(len(population))
    return [population[min(rng.sample(idx, k), key=lambda i: costs[i])] for _ in range(n)]


def expected_offspring(costs):
    """λ·Pi = fi / f_moy pour chaque individu (équation 7a)."""
    f = [fitness_from_cost(c) for c in costs]
    avg = sum(f) / len(f)
    return [fi / avg for fi in f]
