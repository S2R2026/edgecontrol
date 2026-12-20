"""Non-regression du checkpointing de GP."""
import copy
import json

from app.modules.gp import GPConfig, GPEngine
from app.modules.algorithms.catalog import GeneticProgramming
from app.modules.algorithms.task import AlgorithmTask
from app.modules.checkpoint import CheckpointedExecutor, CheckpointParams
from app.modules.pipelines.stages import CheckpointStage


def evaluator(tree, seed):
    # Évaluation déterministe, suffisamment variable pour tester le moteur.
    return abs(tree.compile()({'e': 0.8, 'a0': 0.2, 'ie': 0.4, 'de': 0.1})) + (seed % 13) * 1e-6


def make_engine():
    return GPEngine(GPConfig(pop_size=12, max_generations=8, seed=43), evaluator, ['e', 'a0', 'ie', 'de'])


def test_gp_snapshot_roundtrip_preserves_full_trajectory():
    reference = make_engine()
    reference.initialize()
    reference.step()
    reference.step()
    snap = json.loads(json.dumps(reference.snapshot()))
    recovered = make_engine()
    recovered.restore(copy.deepcopy(snap))
    assert recovered.snapshot() == snap
    while not reference.done:
        reference.step()
    while not recovered.done:
        recovered.step()
    assert recovered.snapshot() == reference.snapshot()


def test_restart_evaluations_are_counted_even_when_algorithm_resets():
    counter = {'n': 0}
    def counted(tree, seed):
        counter['n'] += 1
        return evaluator(tree, seed)
    algo = GeneticProgramming({'pop_size': 12, 'max_generations': 8, 'seed': 43}, counted, ['e', 'a0'])
    task = AlgorithmTask(algo)
    stats = CheckpointedExecutor(CheckpointParams(unit_time=0.6, eta=0.25, enabled=False, seed=7, max_failures=500)).run(task)
    assert stats['failures'] > 0
    assert counter['n'] > algo.evaluations


def test_failure_seed_field_and_repeatability():
    names = [f['name'] for f in CheckpointStage.fields]
    assert 'failure_seed' in names
    class Counter:
        def __init__(self): self.k = 0
        @property
        def done(self): return self.k >= 20
        def step(self): self.k += 1
        def remaining_units(self): return 20 - self.k
        def snapshot(self): return {'k': self.k}
        def restore(self, snap): self.k = snap['k']
    def run(seed):
        events = []
        CheckpointedExecutor(CheckpointParams(eta=0.1, unit_time=1, enabled=False, seed=seed),
                             on_event=lambda kind, t, info: events.append((kind, t))).run(Counter())
        return events
    assert run(7) == run(7)
    assert run(7) != run(8)
