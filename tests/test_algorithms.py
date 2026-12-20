"""Tests des modules « bibliothèque » (sans Flask)."""
import math
import random

import pytest

from app.modules.checkpoint import CheckpointedExecutor, CheckpointParams, model
from app.modules.control_law import Node, random_tree, terminals_for
from app.modules.cost import evaluate_cost
from app.modules.gp import GPConfig, GPEngine
from app.modules.gp import operators as ops
from app.modules.gp.selection import expected_offspring, roulette_wheel
from app.modules.plants.dynamics import DYNAMICS, build


def test_tree_compile_matches_evaluate():
    rng = random.Random(1)
    for _ in range(200):
        t = random_tree(rng, ["e", "a0"], 5)
        env = {"e": rng.uniform(-3, 3), "a0": rng.uniform(-3, 3)}
        a, b = t.evaluate(env), t.compile()(env)
        assert a == b or (math.isnan(a) and math.isnan(b))


def test_tree_roundtrip_and_rejects_bad_variable():
    t = Node("add", [Node("var", value="e"), Node("sin", [Node("const", value=0.5)])])
    assert Node.from_dict(t.to_dict()).key() == t.key()
    with pytest.raises(ValueError):
        Node.from_dict({"v": "__import__"})


def test_protected_operators_never_raise():
    t = Node.from_dict({"op": "div", "args": [{"c": 1.0}, {"op": "log", "args": [{"c": 0.0}]}]})
    assert math.isfinite(t.compile()({}))


def test_crossover_respects_max_depth():
    rng = random.Random(3)
    for _ in range(100):
        a, b = random_tree(rng, ["e"], 6, "full"), random_tree(rng, ["e"], 6, "full")
        c1, c2 = ops.crossover(a, b, rng, max_depth=6)
        assert c1.depth() <= 6 and c2.depth() <= 6


def test_roulette_favours_low_cost():
    rng = random.Random(0)
    picks = roulette_wheel(["good", "bad"], [0.0, 99.0], 2000, rng)
    assert picks.count("good") > 1800
    assert sum(expected_offspring([0.0, 1.0, 3.0])) == pytest.approx(3.0)


def test_cost_epsilon_tradeoff():
    alphas, sigmas = [[0.5]] * 10, [2.0] * 10
    theta, ta, ts = evaluate_cost("quadratic", alphas, sigmas, 1.0, epsilon=0.1)
    assert ta == pytest.approx(0.25) and ts == pytest.approx(4.0) and theta == pytest.approx(0.65)


@pytest.mark.parametrize("kind", DYNAMICS.names())
def test_gp_beats_open_loop(kind):
    d = build(kind)
    ref = 1.0

    def ev(tree, seed):
        a, s = d.simulate(tree.compile(), ref, 120, 0.05)
        return 1e6 if len(a) < 120 else evaluate_cost("quadratic", a, s, ref, 0.01)[0]

    open_loop = ev(Node("const", value=0.0), 0)
    eng = GPEngine(GPConfig(pop_size=24, max_generations=10), ev, terminals_for(d.state_dim))
    eng.run()
    assert eng.best_cost < open_loop


class Counter:
    def __init__(self, n):
        self.n, self.k = n, 0
    done = property(lambda s: s.k >= s.n)
    def step(self): self.k += 1
    def remaining_units(self): return self.n - self.k
    def snapshot(self): return {"k": self.k}
    def restore(self, s): self.k = s["k"]


def test_executor_without_failures_has_no_overhead_but_checkpoints():
    st = CheckpointedExecutor(CheckpointParams(eta=0.0, interval=5, phi_c=0.5)).run(Counter(20))
    assert st["failures"] == 0 and st["useful_time"] == 20
    # checkpoints à 5, 10, 15 ; pas au-delà car il reste trop peu de travail ; pas de sauvegarde finale par défaut
    assert st["checkpoints"] == 3
    assert st["sim_time"] == pytest.approx(20 + 3 * 0.5)
    # l'ancien comportement reste disponible
    st = CheckpointedExecutor(CheckpointParams(eta=0.0, interval=5, phi_c=0.5, final_checkpoint=True)).run(Counter(20))
    assert st["checkpoints"] == 4 and st["sim_time"] == pytest.approx(20 + 4 * 0.5)


def test_executor_recovers_and_completes():
    st = CheckpointedExecutor(CheckpointParams(eta=0.2, phi_c=0.2, p_rollback=0.7, seed=1)).run(Counter(40))
    assert st["failures"] > 0 and st["rollbacks"] + st["restarts"] == st["failures"]
    assert st["useful_time"] == 40


def test_gp_result_identical_despite_failures():
    d = build("first_order")

    def ev(tree, seed):
        a, s = d.simulate(tree.compile(), 1.0, 80, 0.05, 0.02, random.Random(seed))
        return evaluate_cost("quadratic", a, s, 1.0, 0.01)[0]

    def run(eta):
        eng = GPEngine(GPConfig(pop_size=16, max_generations=12, stagnation_generations=99), ev, ["e", "a0"])

        class T(Counter):
            done = property(lambda s: eng.done)
            def step(self): eng.initialize() if not eng.population else eng.step()
            def remaining_units(self): return 13 - eng.generation
            def snapshot(self): return eng.snapshot()
            def restore(self, s): eng.restore(s)

        st = CheckpointedExecutor(CheckpointParams(eta=eta, phi_c=0.2, seed=5)).run(T(0))
        return eng.best_cost, str(eng.best), st["failures"]

    clean, faulty = run(0.0), run(0.2)
    assert faulty[2] > 0
    assert clean[:2] == faulty[:2]


def test_checkpoint_model():
    assert model.checkpoint_interval(10, 20, 1) == 9
    assert model.optimal_interval(50, 1) == pytest.approx(10.0)
    k, h = model.optimal_k(30, 0.05, 0.5, 0.9, 0.5, 2.0)
    assert h <= model.expected_completion_time(30, 1, 0.05, 0.5, 0.9, 0.5, 2.0)
    assert not model.should_checkpoint(0.5, phi_c=1.0)
