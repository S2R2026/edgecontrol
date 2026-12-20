"""Construction d'un algorithme pour un plant, et adaptateur vers l'exécuteur checkpointé."""
from app.modules.control_law import terminals_for
from .base import resolve


def build_algorithm(name, params, evaluator, state_dim, seed_trees=(), context=None, owner_id=None):
    cls = resolve(name, owner_id)
    return cls(params, evaluator, terminals_for(state_dim), seed_trees=seed_trees, context=context)


class AlgorithmTask:
    """Contrat de tâche de checkpoint/executor.py autour de n'importe quel Algorithm.

    on_unit(entry)       : appelé après chaque itération (journal, suivi en direct)
    on_restore(gen)      : appelé après un rollback/restart (gen = génération reprise, -1 = début)
    should_cancel()      : True pour interrompre (lève Cancelled)
    """

    class Cancelled(Exception):
        pass

    def __init__(self, algo, on_unit=None, on_restore=None, should_cancel=None):
        self.algo = algo
        self.on_unit = on_unit or (lambda e: None)
        self.on_restore = on_restore or (lambda g: None)
        self.should_cancel = should_cancel or (lambda: False)

    @property
    def done(self):
        return self.algo.done

    def step(self):
        if self.should_cancel():
            raise AlgorithmTask.Cancelled()
        self.on_unit(self.algo.advance())

    def remaining_units(self):
        return self.algo.remaining_units()

    def snapshot(self):
        return self.algo.snapshot()

    def restore(self, snap):
        self.algo.restore(snap)
        self.on_restore(self.algo.generation if self.algo.started else -1)
