import json, random
from app.modules.gp import GPConfig, make_engine, CaseBase, HybridGPEngine
from app.modules.control_law import terminals_for
from app.modules.checkpoint import CheckpointedExecutor, CheckpointParams


def _ev(tree, seed=0):
    f = tree.compile()
    x, v, cost = 1.0, 0.0, 0.0
    for _ in range(100):
        try:
            u = max(-50, min(50, f({"e": -x, "a0": x, "a1": v, "ie": 0, "de": 0})))
        except Exception:
            return 1e9
        a = u - 2 * x - 0.3 * v
        v += 0.05 * a; x += 0.05 * v; cost += x * x * 0.05
    return cost


def _cfg(**k):
    d = dict(pop_size=16, max_generations=6, seed=3, stagnation_generations=50)
    d.update(k)
    return GPConfig.from_dict(d)


def test_standard_variant_is_plain_engine():
    e = make_engine(_cfg(), _ev, terminals_for(2), variant="standard")
    assert type(e).__name__ == "GPEngine"


def test_all_variants_run_and_restore_exactly():
    for v in ["memetic", "rl", "cbl", "memetic_rl", "hybrid"]:
        a = make_engine(_cfg(), _ev, terminals_for(2), variant=v)
        a.initialize(); a.step(); a.step()
        snap = json.loads(json.dumps(a.snapshot()))
        a.step(); a.step()
        b = make_engine(_cfg(), _ev, terminals_for(2), variant=v)
        b.restore(snap); b.step(); b.step()
        assert abs(a.best_cost - b.best_cost) < 1e-12, v
        assert isinstance(a, HybridGPEngine)


def test_casebase_nearest_and_json():
    cb = CaseBase()
    e = make_engine(_cfg(max_generations=2), _ev, terminals_for(2))
    e.initialize(); e.step()
    cb.add_from_engine("mass_spring", {"m": 1, "k": 2}, e, keep=3)
    cb.add_from_engine("mass_spring", {"m": 5, "k": 9}, e, keep=3)
    near = cb.nearest("mass_spring", {"m": 1.1, "k": 2}, k=1)
    assert near and near[0][1]["params"]["m"] == 1
    cb2 = CaseBase.from_json(cb.to_json())
    trees, info = cb2.seeds("mass_spring", {"m": 1, "k": 2}, k=2, n_max=4)
    assert 0 < len(trees) <= 4


def test_variable_time_executor():
    from campaign.common import GPUnitTask
    e = make_engine(_cfg(max_generations=5), _ev, terminals_for(2), variant="memetic")
    p = CheckpointParams(time_per_eval=0.01, eta=0.0, enabled=True, interval=0.5, seed=1)
    st = CheckpointedExecutor(p, save=lambda s: None, load=lambda: None).run(GPUnitTask(e, variable_time=True))
    assert abs(st["useful_time"] - e.evaluations * 0.01) < 1e-6
