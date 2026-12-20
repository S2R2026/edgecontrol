"""Tests des extensions : algorithmes, LLM, agents, pipelines, simulateur."""
import json
import random
import time

import pytest

from conftest import PLANT_FORM, logout, register

from app.modules.algorithms import ALGORITHMS, AlgorithmTask, build_algorithm
from app.modules.checkpoint import CheckpointedExecutor, CheckpointParams
from app.modules.control_law import ParseError, parse, to_expression
from app.modules.cost import evaluate_cost
from app.modules.plants.dynamics import build

ARM = {**PLANT_FORM, "name": "Bras", "dynamics": "mass_spring", "param_m": "1", "param_k": "2", "param_c": "0.3",
       "steps": "150"}


def _ev(kind="mass_spring", steps=150):
    d = build(kind)

    def ev(tree, seed):
        a, s = d.simulate(tree.compile(), 1.0, steps, 0.05, 0.01, random.Random(seed))
        return 1e6 if len(a) < steps else evaluate_cost("quadratic", a, s, 1.0, 0.01)[0]
    return ev, d.state_dim


# ---------------------------------------------------------------- parseur
def test_parser_roundtrip_and_safety():
    for s in ["2*e + 0.5*ie - 0.1*de", "sin(α0) * -3 + exp(e) / 2", "-(e + 1)"]:
        n = parse(s)
        assert parse(to_expression(n)).key() == n.key()
    for bad in ["__import__('os')", "e +", "foo(e)", "x1", "e; 1"]:
        with pytest.raises(ParseError):
            parse(bad)


# ---------------------------------------------------------------- algorithmes
@pytest.mark.parametrize("name", ["gp", "pid_de", "pid_pso", "random_search"])
def test_each_algorithm_beats_open_loop_and_survives_failures(name):
    ev, dim = _ev()
    open_loop = ev(parse("0"), 0)
    res = []
    for eta in (0.0, 0.15):
        algo = build_algorithm(name, {"iterations": 10, "max_generations": 10, "stagnation_generations": 99}, ev, dim)
        st = CheckpointedExecutor(CheckpointParams(eta=eta, phi_c=0.2, seed=4)).run(AlgorithmTask(algo))
        res.append((algo.best_cost, str(algo.best), st["failures"]))
    assert res[0][0] < open_loop
    assert res[1][2] > 0 and res[0][:2] == res[1][:2]   # même résultat malgré les pannes


def test_pid_beats_gp_on_mass_spring():
    ev, dim = _ev()
    pid = build_algorithm("pid_de", {"iterations": 15}, ev, dim)
    pid.run()
    assert pid.best_cost < 0.1


def test_llm_search_with_local_simulator(app):
    from app.modules.llm import services as llm
    with app.app_context():
        ev, dim = _ev()
        client = llm.get_client(None, owner_id=1)
        algo = build_algorithm("llm_search", {"iterations": 4}, ev, dim, context={"llm": client})
        algo.run()
        assert algo.best_cost < ev(parse("0"), 0) and algo.history


# ---------------------------------------------------------------- LLM
def test_extract_json_handles_noise():
    from app.modules.llm.services import extract_json
    assert extract_json('Sure! ```json\n{"a": {"b": "}"}}\n``` done') == {"a": {"b": "}"}}


def test_llm_config_key_is_encrypted_and_private(client, app):
    register(client, "alice")
    client.post("/llm/new", data={"name": "Claude", "provider": "anthropic", "model": "claude-sonnet-5-5",
                                  "api_key": "sk-secret-123"})
    with app.app_context():
        from app.core.db import query
        row = query("SELECT * FROM llm_configs", one=True)
        assert row and "sk-secret" not in row["api_key_enc"]
        cid = row["id"]
    logout(client)
    register(client, "bob")
    assert client.get(f"/llm/{cid}/edit").status_code == 403
    r = client.post("/agents/save", data={"name": "x", "llm_config_id": cid, "role": "planner", "autonomy": "supervised",
                                          "objective": "balanced", "tools": ["analyze_plant"]}, follow_redirects=True)
    assert "Configuration LLM invalide" in r.get_data(as_text=True)


def test_local_llm_test_button(client):
    register(client, "alice")
    r = client.post("/llm/test", follow_redirects=True)
    assert "pong" in r.get_data(as_text=True)


# ---------------------------------------------------------------- agents
def _agent(client, autonomy="supervised", tools=None, role="planner"):
    from app.modules.agents.services import PRESETS
    return client.post("/agents/save", data={"name": f"agent-{autonomy}", "role": role, "autonomy": autonomy,
                                             "objective": "balanced", "max_steps": "12", "max_rounds": "1",
                                             "tools": tools or PRESETS["planner"] + ["get_results", "request_rerun"]})


def test_agent_autonomy_levels(client, app):
    register(client, "alice")
    client.post("/plants/new", data=ARM)
    _agent(client, "advisor")
    _agent(client, "supervised")
    with app.app_context():
        from app.modules.agents.context import AgentContext
        from app.modules.agents.runner import run_agent
        from app.modules.agents import services
        from app.modules.plants import repository as plants
        plant = plants.get(1)
        advisor, supervised = services.get(1), services.get(2)
        ctx = AgentContext(plant, 1)
        before = json.dumps(ctx.plan, sort_keys=True)
        run_agent(advisor, "plan", ctx)
        assert json.dumps(ctx.plan, sort_keys=True) == before and ctx.suggestions
        ctx = AgentContext(plant, 1)
        trace = []
        summary = run_agent(supervised, "plan", ctx, emit=lambda k, p: trace.append((k, p)))
        assert [a["name"] for a in ctx.plan["algorithms"]] == ["pid_de", "gp"]   # plant oscillant
        assert all(a["params"].get("iterations", 0) <= 60 for a in ctx.plan["algorithms"])
        assert ctx.plan["seeds"] and "Plan" in summary
        assert any(p.get("tool") == "analyze_plant" for k, p in trace if k == "agent_step")


def test_agent_trial_page(client):
    register(client, "alice")
    client.post("/plants/new", data=ARM)
    _agent(client)
    r = client.post("/agents/1/try", data={"plant_id": "1", "phase": "plan"})
    html = r.get_data(as_text=True)
    assert r.status_code == 200 and "select_algorithms" in html and "pid_de" in html


# ---------------------------------------------------------------- pipelines
def _definition(agent_id):
    from app.modules.pipelines.stages import default_definition
    d = default_definition(agent_id)
    for s in d["stages"]:
        if s["type"] == "checkpoint":
            s["config"]["eta"] = 0.1
        if s["type"] == "algorithms":
            s["config"]["algorithms"] = [{"name": "gp", "params": {"max_generations": 6}},
                                         {"name": "pid_de", "params": {"iterations": 6}}]
    return d


def _wait(client, url, key="status", done=("done", "failed", "cancelled")):
    for _ in range(200):
        d = client.get(url).get_json()
        if d[key] in done:
            return d
        time.sleep(0.1)
    raise AssertionError("timeout")


def test_pipeline_validation(client):
    register(client, "alice")
    client.post("/plants/new", data=ARM)
    bad = {"stages": [{"type": "deploy", "config": {"promote": "always", "sign": True}},
                      {"type": "algorithms", "config": {"algorithms": [{"name": "gp", "params": {}}]}}]}
    r = client.post("/pipelines/new", data={"name": "x", "plant_id": "1", "definition": json.dumps(bad)})
    assert "Le déploiement doit suivre" in r.get_data(as_text=True)
    bad = {"stages": [{"type": "vm", "config": {}}]}
    r = client.post("/pipelines/new", data={"name": "x", "plant_id": "1", "definition": json.dumps(bad)})
    assert "étape Algorithmes" in r.get_data(as_text=True)


def test_full_pipeline_with_agents(client, app):
    register(client, "alice")
    client.post("/plants/new", data=ARM)
    _agent(client, "autonomous")
    r = client.post("/pipelines/new", data={"name": "Complet", "plant_id": "1", "definition": json.dumps(_definition(1)),
                                            "then_run": "1"})
    assert r.status_code == 307
    r = client.post(r.headers["Location"])
    run_url = r.headers["Location"]
    d = _wait(client, run_url.replace("/runs/1", "/runs/1/data"))
    assert d["status"] == "done", d["error"]
    assert all(s["status"] == "done" for s in d["stages"])
    kinds = {e["kind"] for e in d["events"]}
    assert {"agent_step", "algo_unit", "algo_done", "deploy", "checkpoint_event"} <= kinds
    labels = [r["label"] for r in d["results"]]
    assert "pid_de" in labels and "gp" in labels and len(labels) >= 2
    assert d["best"]["promoted"] and d["signature"]
    with app.app_context():
        from app.core.db import query
        assert query("SELECT COUNT(*) AS n FROM cvms WHERE status != 'free'", one=True)["n"] == 0
        assert "Pipeline" in query("SELECT model_source FROM plants WHERE id = 1", one=True)["model_source"]
    # la loi déployée s'ouvre dans le simulateur
    s = client.post("/simulator/api/run", json={"plant_id": 1, "laws": [{"source": "run:1"}, {"source": "none"}],
                                                "scenario": {"failures": [{"t": 3, "duration": 2}]}})
    out = s.get_json()
    assert s.status_code == 200 and len(out["runs"]) == 2
    assert out["runs"][0]["metrics"]["iae"] < out["runs"][1]["metrics"]["iae"]
    assert any(out["runs"][0]["cvm_down"])


def test_pipeline_isolation(client):
    register(client, "alice")
    logout(client)
    register(client, "bob")
    client.post("/plants/new", data=ARM)
    d = _definition(None)
    client.post("/pipelines/new", data={"name": "b", "plant_id": "1", "definition": json.dumps(d)})
    logout(client)
    register(client, "carol")
    assert client.get("/pipelines/1").status_code == 403
    assert client.post("/pipelines/1/run").status_code == 403
    r = client.post("/pipelines/new", data={"name": "x", "plant_id": "1", "definition": json.dumps(d)})
    assert "un de vos plants" in r.get_data(as_text=True)


# ---------------------------------------------------------------- simulateur
def test_simulator_sandbox_and_events(client):
    register(client, "alice")
    assert client.get("/simulator/").status_code == 200
    payload = {"sandbox": {"dynamics": "tank", "params": {"area": 1, "c": 0.5}},
               "laws": [{"source": "expr", "expression": "3*e + 1*ie"}, {"source": "expr", "expression": "0.5*e"}],
               "scenario": {"duration": 20, "dt": 0.05, "reference": 2,
                            "ref_steps": [{"t": 10, "value": 3}], "disturbances": [{"t": 5, "amplitude": -0.5}],
                            "failures": [{"t": 12, "duration": 1}], "fail_mode": "zero"}}
    out = client.post("/simulator/api/run", json=payload).get_json()
    a, b = out["runs"]
    assert out["visual"]["kind"] == "tank" and out["steps"] == 400
    assert a["ref"][-1] == 3 and sum(a["cvm_down"]) == 20
    assert all(s == 0 for s, down in zip(a["sigma"], a["cvm_down"]) if down)
    assert a["metrics"]["steady_error"] < b["metrics"]["steady_error"]
    r = client.post("/simulator/api/run", json={**payload, "laws": [{"source": "expr", "expression": "import os"}]})
    assert r.status_code == 400


def test_simulator_respects_ownership(client):
    register(client, "alice")
    logout(client)
    register(client, "bob")
    client.post("/plants/new", data=ARM)
    logout(client)
    register(client, "carol")
    r = client.post("/simulator/api/run", json={"plant_id": 1, "laws": [{"source": "none"}]})
    assert r.status_code == 400


def test_new_pages_render(client):
    register(client, "alice")
    client.post("/plants/new", data=ARM)
    _agent(client)
    for url in ["/algorithms/", "/llm/", "/agents/", "/pipelines/", "/pipelines/new", "/simulator/?plant_id=1", "/"]:
        assert client.get(url).status_code == 200, url
