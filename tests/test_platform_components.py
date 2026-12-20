"""Plateforme : interrupteurs, formules, indicateurs, composants (edges, actionneurs, plants), guide algorithmes."""
import json
import random

import pytest

from app.modules.formulas.expr import FormulaError, check, compile_expr
from conftest import PLANT_FORM, login, logout, register


def _setup(client, name="alice", **plant):
    register(client, name)
    login(client, name)
    client.post("/plants/new", data={**PLANT_FORM, **plant}, follow_redirects=True)


def _formula(client, kind, name, **raw):
    import re
    r = client.post("/formulas/save", data={"kind": kind, "name": name, **raw}, follow_redirects=True)
    m = re.search(r"Formule enregistrée : user:(\d+)", r.get_data(as_text=True))
    assert m, r.get_data(as_text=True)[:3000]
    return int(m.group(1))


# ---------------------------------------------------------------- expressions sûres
@pytest.mark.parametrize("bad", [
    "__import__('os').system('id')", "x.__class__", "(1).real", "[1, 2][0]", "lambda: 1", "open('f')",
    "'abc'", "{1: 2}", "[x for x in (1, 2)]", "unknown + 1", "e if", "sin", "max(1)",
])
def test_expression_whitelist_rejects(bad):
    with pytest.raises(FormulaError):
        check(bad, ["e", "x"])


def test_expression_evaluates_and_contains_errors():
    f = compile_expr("clip(e, -1, 1) + (2 if e > 0 else -2) + sat(e, 0.5) + step(e) + pi*0", ["e"])
    assert f({"e": 3}) == 1 + 2 + 0.5 + 1
    assert f({"e": -3}) == -1 - 2 - 0.5 + 0
    assert compile_expr("1/e", ["e"])({"e": 0}) != compile_expr("1/e", ["e"])({"e": 0})   # NaN
    assert compile_expr("10**10**10", [])({}) != compile_expr("10**10**10", [])({})       # débordement → NaN, sans blocage
    assert compile_expr("log(e)", ["e"])({"e": -1}) != compile_expr("log(e)", ["e"])({"e": -1})


# ---------------------------------------------------------------- formules utilisées par les autres modules
def test_cost_formula_in_experiment_and_pipeline(client, app):
    _setup(client)
    fid = _formula(client, "cost", "Dépassement pénalisé", theta_alpha="e*e + 10*max(0, -e)**2", theta_sigma="s*s")
    with app.app_context():
        from app.modules.cost import evaluate_cost
        th, ta, ts = evaluate_cost(f"user:{fid}", [[1.2]] * 4, [1.0] * 4, 1.0, 0.1)
        assert ta == pytest.approx(0.04 + 10 * 0.04) and ts == pytest.approx(1.0) and th == pytest.approx(ta + 0.1)
    page = client.get("/experiments/new").get_data(as_text=True)
    assert f"user:{fid}" in page
    stages = [{"type": "plant", "config": {}}, {"type": "vm", "config": {}},
              {"type": "algorithms", "config": {"cost_fn": f"user:{fid}",
                                                "algorithms": [{"name": "pid_de", "params": {"pop_size": 6, "iterations": 2}}]}}]
    assert client.post("/studio/api/pipeline/validate", json={"definition": {"stages": stages}}).get_json()["ok"]
    logout(client)
    register(client, "mallory")
    login(client, "mallory")
    r = client.post("/studio/api/pipeline/validate", json={"definition": {"stages": stages}}).get_json()
    assert not r["ok"] and "coût" in r["error"]


def test_dynamics_formula_becomes_plant_type(client, app):
    register(client, "alice")
    login(client, "alice")
    fid = _formula(client, "dynamics", "Réservoir linéaire", equations="a0' = (s - k*a0)/A", params="A = 1\nk = 0.5",
                   states="niveau", initial="0", bounds="a0 >= 0", visual="tank")
    assert f"user:{fid}" in client.get("/plants/new").get_data(as_text=True)
    client.post("/plants/new", data={**PLANT_FORM, "dynamics": f"user:{fid}", "param_A": "2", "param_k": "0.5"},
                follow_redirects=True)
    with app.app_context():
        from app.modules.plants import repository, services
        p = repository.list_for({"id": 1, "role": "admin"})[0]
        assert p["dynamics"] == f"user:{fid}" and json.loads(p["params"])["A"] == 2
        d = services.build_dynamics(p)
        out = d.run_scenario(lambda env: 1.0, 400, 0.05)
        assert abs(out["alpha"][-1][0] - 2.0) < 0.1          # régime établi σ/k = 2
        tree = {"op": "mul", "args": [{"c": 3.0}, {"v": "e"}]}
        services.simulate_law(p, tree)
    # suppression refusée tant qu'un plant l'utilise
    r = client.post(f"/formulas/{fid}/delete", follow_redirects=True).get_data(as_text=True)
    assert "Utilisée par 1 plant" in r


def test_metric_formula_in_campaign_with_direction(client, app):
    _setup(client)
    fid = _formula(client, "metric", "Temps dans la bande", expr="100*step(0.05*abs(ref) - abs(e))",
                   aggregate="mean", window="all", better="higher", unit="%")
    info = client.get("/scenarios/api/list?plant_id=1").get_json()
    assert info["scenarios"]
    sid = client.post("/scenarios/api/save", json={"name": "S", "scenario": {"duration": 5, "measures": [f"user:{fid}", "iae"]}}).get_json()["id"]
    r = client.post("/scenarios/campaigns/new", data={"plant_id": 1, "name": "C", "laws": ["none"], "expr1": "3*e + 1*ie",
                                                     "scenarios": [sid]}, follow_redirects=False)
    cid = int(r.headers["Location"].rstrip("/").split("/")[-1])
    import time
    for _ in range(100):
        d = client.get(f"/scenarios/campaigns/{cid}/data").get_json()
        if d["status"] == "done":
            break
        time.sleep(0.05)
    res = d["results"]
    assert res["metric_info"][f"user:{fid}"]["better"] == "higher"
    open_loop, pi = res["cells"]["0|0"], res["cells"]["1|0"]
    assert pi["metrics"][f"user:{fid}"] > open_loop["metrics"][f"user:{fid}"]
    # studio : l'indicateur est proposé et calculé dans l'aperçu
    pv = client.post("/studio/api/preview", json={"plant_id": 1, "scenario": {"duration": 5, "dt": 0.05},
                                                  "laws": [{"source": "lib:pi"}], "measures": [f"user:{fid}"]}).get_json()
    assert pv["runs"][0]["metrics"][f"user:{fid}"] is not None and pv["metric_info"][f"user:{fid}"]["unit"] == "%"


def test_law_formula_and_library_as_law_sources(client):
    _setup(client)
    fid = _formula(client, "law", "Ma loi", expr="5*e + 1*ie")
    lib = client.post("/simulator/api/run", json={"plant_id": 1, "laws": [{"source": f"formula:{fid}"}, {"source": "lib:pid"}],
                                                  "scenario": {"duration": 3}}).get_json()
    assert lib["runs"][0]["label"] == "Ma loi" and lib["runs"][1]["label"] == "PID"
    assert "formula:%d" % fid in client.get("/studio/").get_data(as_text=True)
    logout(client)
    register(client, "mallory")
    login(client, "mallory")
    client.post("/plants/new", data=PLANT_FORM, follow_redirects=True)
    r = client.post("/simulator/api/run", json={"plant_id": 2, "laws": [{"source": f"formula:{fid}"}]})
    assert r.status_code == 400


def test_formula_check_preview_and_errors(client):
    _setup(client)
    ok = client.post("/formulas/api/check", json={"kind": "actuator", "raw": {"expr": "lim*tanh(u/lim)", "params": "lim = 2"}}).get_json()
    assert ok["ok"] and max(ok["preview"]["series"][1]["data"]) <= 2.0
    bad = client.post("/formulas/api/check", json={"kind": "dynamics", "raw": {"equations": "a0' = s - os.system(1)"}}).get_json()
    assert not bad["ok"]
    bad2 = client.post("/formulas/api/check", json={"kind": "dynamics", "raw": {"equations": "a1' = s"}}).get_json()
    assert not bad2["ok"] and "consécutifs" in bad2["error"]
    m = client.post("/formulas/api/check", json={"kind": "metric", "raw": {"expr": "abs(e)", "aggregate": "max", "window": "all"},
                                                  "plant_id": 1}).get_json()
    assert m["ok"] and m["preview"]["values"]["valeur"] > 0
    page = client.get("/formulas/?kind=dynamics&from=van_der_pol").get_data(as_text=True)
    assert "mu*(1 - a0*a0)*a1" in page


# ---------------------------------------------------------------- composants : actionneurs, edges, plants
def test_actuator_chain_changes_the_response(app):
    from app.modules.plants.dynamics import build
    d = build("first_order")
    law = lambda env: 5.0  # noqa: E731
    ideal = d.run_scenario(law, 100, 0.05)
    d.actuator_spec = [{"type": "saturation", "params": {"limit": 1.0}}, {"type": "lag", "params": {"tau": 0.5}}]
    sat = d.run_scenario(law, 100, 0.05)
    assert max(sat["sigma_applied"]) <= 1.0 + 1e-9 and sat["sigma_applied"][0] < 1.0
    assert sat["alpha"][-1][0] < ideal["alpha"][-1][0]
    assert sat["sigma"] == ideal["sigma"]                     # la commande CVM est inchangée
    d.actuator_spec, d.delay_steps = [], 10
    delayed = d.run_scenario(law, 100, 0.05)
    assert delayed["sigma_applied"][:10] == [0.0] * 10 and delayed["sigma_applied"][10] == 5.0


def test_user_actuator_and_plant_config(client, app):
    _setup(client)
    fid = _formula(client, "actuator", "Saturation douce", expr="lim*tanh(u/lim)", params="lim = 2")
    chain = [{"type": "deadzone", "params": {"width": 0.1}}, {"type": f"user:{fid}", "params": {"lim": 1.5}}]
    r = client.post("/plants/1/config", data={"edge_id": "2", "actuators_json": json.dumps(chain), "param_tau": "1", "param_gain": "2"},
                    follow_redirects=True)
    assert "Configuration du plant mise à jour" in r.get_data(as_text=True)
    with app.app_context():
        from app.modules.plants import repository, services
        p = repository.get(1)
        assert p["edge_id"] == 2 and json.loads(p["actuators"])[1]["params"]["lim"] == 1.5
        out = services.build_dynamics(p).run_scenario(lambda env: 10.0, 50, 0.05)
        assert max(out["sigma_applied"]) <= 1.5
    page = client.get("/plants/1").get_data(as_text=True)
    assert "Zone morte → Saturation douce" in page
    bad = client.post("/plants/1/config", data={"edge_id": "1", "actuators_json": '[{"type": "turbo"}]'}, follow_redirects=True)
    assert "Actionneur inconnu" in bad.get_data(as_text=True)


def test_edges_topology_allocation_and_latency(client, app):
    register(client, "admin")
    login(client, "admin")
    client.post("/vms/edge", data={"name": "Edge-Nord", "location": "Lille", "latency_ms": "50"}, follow_redirects=True)
    client.post("/vms/cvm", data={"name": "CVM-N1", "mips": "9000", "ram_mb": "2048", "edge_id": "3"}, follow_redirects=True)
    client.post("/plants/new", data={**PLANT_FORM, "edge_id": "3"}, follow_redirects=True)
    page = client.get("/vms/").get_data(as_text=True)
    assert "Edge-Nord" in page and "CVM-N1" in page and "Four 1" in page
    with app.app_context():
        from app.modules.plants import repository, services
        from app.modules.vms import services as vms
        p = repository.get(1)
        assert vms.loop_delay_steps(p["edge_id"], p["dt"]) == 2       # 2 × 50 ms / 0.05 s
        assert services.build_dynamics(p).delay_steps == 2
        cvm = vms.allocate_cvm(p["id"], edge_id=p["edge_id"])
        assert cvm["name"] == "CVM-N1"
        vms.release_cvm(cvm["id"])
        e2 = [e for e in vms.list_edges() if e["name"] == "Edge-2"][0]
        cvm = vms.allocate_cvm(p["id"], edge_id=e2["id"])
        assert cvm["edge_id"] == e2["id"]
        vms.release_cvm(cvm["id"])
    r = client.post("/vms/edge/3/delete", follow_redirects=True).get_data(as_text=True)
    assert "Déplacez ou supprimez" in r


def test_new_builtin_plant_types(app):
    from app.modules.plants.dynamics import build
    m = build("dc_motor")
    out = m.run_scenario(lambda env: 1.0, 400, 0.01)
    assert not out["diverged"] and out["alpha"][-1][0] > 0.5
    p = build("pendulum")
    assert p.run_scenario(lambda env: 0.0, 200, 0.05)["alpha"][-1][0] != 0.2   # tombe sans commande


# ---------------------------------------------------------------- interrupteurs et guide algorithmes
def test_studio_bootstrap_has_toggles_costs_and_metrics(client):
    _setup(client)
    fid = _formula(client, "cost", "C", theta_alpha="e*e", theta_sigma="0")
    html = client.get("/studio/").get_data(as_text=True)
    assert 'id="tog-gp"' in html and 'id="tog-ck"' in html and f'"user:{fid}"' in html and 'id="kpi-btn"' in html
    stages = [{"type": "plant", "config": {}}, {"type": "vm", "config": {}},
              {"type": "checkpoint", "config": {"enabled": False}},
              {"type": "algorithms", "config": {"algorithms": [{"name": "pid_de", "params": {"pop_size": 6, "iterations": 2}}]}}]
    r = client.post("/studio/api/pipeline/run", json={"plant_id": 1, "definition": {"stages": stages}}).get_json()
    import time
    for _ in range(200):
        d = client.get(r["data_url"]).get_json()
        if d["status"] not in ("queued", "running"):
            break
        time.sleep(0.05)
    assert d["status"] == "done"
    assert not any(e["kind"] == "checkpoint_event" and e.get("event") == "checkpoint" for e in d["events"])
    assert {x["algorithm"] for x in d["results"]} == {"pid_de"}


def test_algorithm_developer_guide(client):
    register(client, "alice")
    login(client, "alice")
    page = client.get("/my-algorithms/guide").get_data(as_text=True)
    for needle in ("edge-algo/1", "history", "state", "Grammaire des lois", "Algorithme intégré", "load_state"):
        assert needle in page
    schema = client.get("/my-algorithms/protocol/edge-algo-1.schema.json").get_json()
    assert set(schema["$defs"]["response"]["required"]) == {"laws"}
    assert "history" in schema["$defs"]["request"]["properties"]
    ok = client.post("/my-algorithms/api/check-response", json={"text": '{"laws": ["4*e + ie", "3*e +"], "done": true}'}).get_json()
    assert ok["ok"] and [x["ok"] for x in ok["laws"]] == [True, False] and ok["done"]
    bad = client.post("/my-algorithms/api/check-response", json={"text": '{"laws": "4*e"}'}).get_json()
    assert not bad["ok"]
    assert client.get("/my-algorithms/examples/edge_algo_sdk.py").status_code == 200


def test_sdk_runs_offline():
    import importlib.util
    import os
    path = os.path.join(os.path.dirname(__file__), "..", "app", "modules", "user_algorithms", "examples", "edge_algo_sdk.py")
    spec = importlib.util.spec_from_file_location("sdk", path)
    sdk = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sdk)

    class A(sdk.EdgeAlgorithm):
        def next_laws(self, req, history, state):
            kp, ki, kd = sdk.gains(history[0]["expr"])
            return [sdk.linear_law({"e": kp + 1, "ie": ki, "de": kd})]

    hist = sdk.run_local(A(), iterations=3)
    assert hist[0]["cost"] < 1
    with pytest.raises(sdk.ProtocolError):
        sdk.validate_response({"laws": ["import os"]}, ["e"])
    random.seed(0)
