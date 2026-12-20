"""Tests des corrections du modèle de checkpoint et du Monte-Carlo."""
import math

import pytest

from app.modules.checkpoint import model
from app.modules.checkpoint.executor import CheckpointParams
from app.modules.checkpoint.montecarlo import mean_ci, monte_carlo, paired_gain


def test_time_without_checkpoint_matches_closed_form():
    # (e^{ηw} − 1)(1/η + δ) ; η = 0 → durée de la tâche
    assert model.expected_time_without_checkpoint(30, 0.05, 2.0) == pytest.approx(math.expm1(1.5) * 22)
    assert model.expected_time_without_checkpoint(30, 0.0, 2.0) == 30


def test_best_strategy_prefers_no_checkpoint_when_saving_is_expensive():
    k, h = model.best_strategy(30, 0.05, 10.0, 0.9, 0.5, 2.0)
    assert k == 0 and h == pytest.approx(model.expected_time_without_checkpoint(30, 0.05, 2.0))
    k, _ = model.best_strategy(30, 0.05, 0.5, 0.9, 0.5, 2.0)
    assert k == 7  # inchangé pour la configuration de référence


def test_mean_ci():
    m, sd, ci = mean_ci([1.0, 2.0, 3.0])
    assert m == 2 and sd == pytest.approx(1.0) and ci == pytest.approx(1.96 / math.sqrt(3))
    assert mean_ci([5.0]) == (5.0, 0.0, 0.0)


def test_monte_carlo_reproduces_published_reference_values():
    """Les valeurs des Tables 7-10 (200 runs, graine 7, sans sauvegarde finale) restent reproductibles."""
    base = CheckpointParams(unit_time=0.5, phi_c=0.5, eta=0.05, p_rollback=0.9, rollback_cost=0.5,
                            restart_cost=2.0, max_failures=5000)
    none = monte_carlo(60, CheckpointParams(**{**base.to_dict(), "enabled": False}))
    young = monte_carlo(60, base)
    assert none["mean_time"] == pytest.approx(77.08, abs=0.01)
    assert young["mean_time"] == pytest.approx(42.63, abs=0.01)
    assert none["ci95"] > 0 and len(young["times"]) == 200
    g = paired_gain(none, young)
    assert g["gain_pct"] == pytest.approx(44.69, abs=0.01) and g["ci95_pct"] > 0
