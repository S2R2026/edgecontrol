"""Tests de la campagne « GP et ses variantes » : catalogue, traçabilité, exécution miniature de tout le plan."""
import json

import pytest

MINI = {"gp_seeds": 2, "gp_pop": 10, "gp_generations": 4, "de_pop": 6, "de_iterations": 3, "noise_seeds": 2,
        "mc_runs": 20, "mc_sweep_runs": 10, "gc_runs": 3, "gc_sweep_runs": 2,
        "v_seeds": 2, "v_pop": 12, "v_generations": 4, "budget_evals": 150, "cases": 3, "hp_seeds": 2,
        "reopt_runs": 2, "reopt_generations": 3, "ck_runs": 2, "exact_runs": 1, "robust_seeds": 1,
        "other_seeds": 1, "long_horizon": 30.0}


@pytest.fixture
def campaign_dir(tmp_path, monkeypatch):
    monkeypatch.setenv("EDGE_CAMPAIGN_DIR", str(tmp_path))
    from campaign import common
    monkeypatch.setitem(common.PROFILES, "mini", MINI)
    return tmp_path


def test_catalog_and_traceability():
    from campaign.catalog import (ARTICLE_TESTS, BY_ID, CATALOG, DOMAINS, HYPOTHESES, LIMITS, PARTS, QUESTIONS,
                                  VARIANT_TESTS, plan_markdown, resolve, traceability)
    assert len(BY_ID) == len(CATALOG) == 68 and len(ARTICLE_TESTS) == 41 and len(VARIANT_TESTS) == 27
    assert sorted(sum((d for _, d in PARTS.values()), [])) == sorted(DOMAINS)
    assert "Partie I" in plan_markdown() and "Partie II" in plan_markdown()
    for t in CATALOG:
        assert t.domain in DOMAINS and t.question in QUESTIONS and t.criterion and t.objective
        assert all(h in HYPOTHESES for h in t.hypotheses) and all(x in LIMITS for x in t.limits)
        assert all(d in BY_ID and CATALOG.index(BY_ID[d]) < CATALOG.index(t) for d in t.depends)
        mod, fn = t.runner.split(":")
        assert callable(getattr(__import__(f"campaign.{mod}", fromlist=[fn]), fn))
    q, h, lim = traceability()
    assert all(q.values()) and all(h.values()) and all(lim.values())   # tout est couvert par au moins un test
    assert [t.id for t in resolve(["B-03"])] == ["A-01", "A-03", "B-01", "B-03"]


def test_whole_plan_runs(campaign_dir, capsys):
    from campaign import run_all, status, status_tests
    assert run_all.main(["--profile", "mini", "--jobs", "2"]) == 0
    st = status.load()["tests"]
    assert all(t["state"] == status.DONE for t in st.values()), st
    assert st["A-02"]["verdict"] == "OK"          # GP standard strictement inchangé
    assert st["E-01"]["verdict"] == "OK"          # reprise exacte de toutes les variantes
    assert st["F-03"]["verdict"] == "DÉCISION"
    assert (campaign_dir / "A-03" / "casebase.json").exists()
    s = json.loads((campaign_dir / "F-03" / "summary.json").read_text(encoding="utf-8"))
    assert s["chosen"] in s["scores"]
    assert (campaign_dir / "RAPPORT.md").exists()
    capsys.readouterr()
    assert status_tests.main([]) == 0
    out = capsys.readouterr().out
    assert "F-03" in out and "GP-01" in out


def test_failed_test_is_reported_without_stopping(campaign_dir, monkeypatch):
    from campaign import run_all, status
    from campaign.catalog import BY_ID
    monkeypatch.setattr(BY_ID["A-02"], "runner", "tests_reference:inexistant")
    assert run_all.main(["--profile", "mini", "--only", "A-02", "A-03", "--jobs", "1"]) == 1
    st = status.load()["tests"]
    assert st["A-02"]["state"] == status.FAILED and "error.txt" in st["A-02"]["error"]
    assert st["A-03"]["state"] == status.DONE
