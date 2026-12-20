"""Studio du simulateur : langage de scénario, aperçu, import, LLM/agents, pipeline de bout en bout."""
import io
import json
import time

from app.modules.studio import dsl
from conftest import PLANT_FORM, login, logout, register


def _setup(client):
    register(client, "alice")
    login(client, "alice")
    client.post("/plants/new", data=PLANT_FORM, follow_redirects=True)
    return 1


# ---------------------------------------------------------------- langage
def test_dsl_parse_full_example():
    text = """# panne longue
durée 20 s
Référence 1,5
bruit 0.02
saturation 4
panne σ zéro
répétitions 3
mesures iae, recovery_time

à 5 s : consigne 2
à 8 s : choc -0.5
a 12 : panne 2 s
"""
    d, errors = dsl.parse(text, known_measures={"iae", "recovery_time"})
    assert errors == []
    assert d["duration"] == 20 and d["reference"] == 1.5 and d["noise"] == 0.02 and d["sigma_limit"] == 4
    assert d["fail_mode"] == "zero" and d["repetitions"] == 3 and d["measures"] == ["iae", "recovery_time"]
    assert d["ref_steps"] == [{"t": 5.0, "value": 2.0}]
    assert d["disturbances"] == [{"t": 8.0, "amplitude": -0.5}]
    assert d["failures"] == [{"t": 12.0, "duration": 2.0}]


def test_dsl_errors_have_line_numbers_and_roundtrip():
    d, errors = dsl.parse("durée 10\nà 3 s : explosion 4\nà 20 s : choc 1\nn'importe quoi\nmesures foo", known_measures={"iae"})
    lines = {e["line"] for e in errors}
    assert {2, 4, 5} <= lines
    assert any("dépasse la durée" in e["message"] for e in errors)
    ok = {"duration": 15, "reference": 2, "noise": 0.1, "sigma_limit": 50, "fail_mode": "hold", "repetitions": 1,
          "ref_steps": [{"t": 4, "value": 3}], "disturbances": [{"t": 6, "amplitude": -1}],
          "failures": [{"t": 9, "duration": 1.5}], "measures": []}
    back, errors = dsl.parse(dsl.format(ok))
    assert errors == []
    assert back == {**ok, "duration": 15.0, "reference": 2.0}


# ---------------------------------------------------------------- page et API
def test_studio_page_and_grouped_nav(client):
    _setup(client)
    r = client.get("/studio/")
    html = r.get_data(as_text=True)
    assert r.status_code == 200
    for needle in ("Scénario", "Algorithmes", "Pipeline et LLM", "Lancer", "dlg-import", "studio.js"):
        assert needle in html
    assert 'class="navgroup"' in html and "Outils" in html and "Scène animée" in html


def test_studio_empty_state_without_plant(client):
    register(client, "bob")
    login(client, "bob")
    html = client.get("/studio/").get_data(as_text=True)
    assert "Enregistrer un plant" in html and "studio.js" not in html


def test_parse_format_and_preview(client):
    pid = _setup(client)
    r = client.post("/studio/api/scenario/parse", json={"text": "durée 5\nà 2 s : panne 1 s\nà 1 s : choc -0.3"}).get_json()
    assert r["errors"] == [] and r["definition"]["failures"] == [{"t": 2.0, "duration": 1.0}]
    t = client.post("/studio/api/scenario/format", json={"definition": r["definition"]}).get_json()["text"]
    assert "à 2 s : panne 1 s" in t
    pv = client.post("/studio/api/preview", json={"plant_id": pid, "scenario": {**r["definition"], "dt": 0.05},
                                                  "laws": [{"source": "expr", "expression": "3*e + 1*ie"}, {"source": "none"}]}).get_json()
    assert len(pv["runs"]) == 2 and len(pv["runs"][0]["y"]) <= 500
    assert any(pv["runs"][0]["down"]) and "iae" in pv["runs"][0]["metrics"]
    bad = client.post("/studio/api/preview", json={"plant_id": pid, "laws": [{"source": "expr", "expression": "3*e +"}]})
    assert bad.status_code == 400


def test_import_template_and_file_then_test(client):
    pid = _setup(client)
    r = client.post("/studio/api/algorithms/import", data={"kind": "template", "name": "PI", "template": "{kp}*e + {ki}*ie",
                                                          "params_text": "kp 0 10 3\nki 0 5 1"}).get_json()
    assert r["name"].startswith("user:") and r["name"] in r["algorithms"]
    assert r["algorithms"][r["name"]]["presets"]["rapide"]["iterations"] == 5
    spec = json.dumps({"kind": "template", "name": "PD", "template": "{kp}*e + {kd}*de",
                       "params": [{"name": "kp", "min": 0, "max": 10}, {"name": "kd", "min": 0, "max": 3}]})
    r2 = client.post("/studio/api/algorithms/import", data={"kind": "template", "file": (io.BytesIO(spec.encode()), "pd.json")},
                     content_type="multipart/form-data").get_json()
    assert r2["algorithms"][r2["name"]]["label"] == "PD"
    out = client.post("/studio/api/algorithms/test", json={"name": r["name"], "plant_id": pid}).get_json()
    assert out["best_cost"] < 1e6 and "e" in out["best_law"]
    err = client.post("/studio/api/algorithms/import", data={"kind": "template", "template": "{kp}*e", "params_text": ""})
    assert err.status_code == 400


def test_llm_agent_and_isolation(client):
    _setup(client)
    r = client.post("/studio/api/llm", json={"provider": "local_sim", "model": "expert-rules-v1", "name": "Local"}).get_json()
    assert r["id"] and r["llms"][0]["name"] == "Local"
    assert client.post("/studio/api/llm/test", json={"config_id": r["id"]}).get_json()["ok"]
    a = client.post("/studio/api/agents", json={"name": "Planif", "autonomy": "advisor", "llm_config_id": r["id"]}).get_json()
    assert a["agents"][0]["llm_config_id"] == r["id"] and a["agents"][0]["autonomy"] == "advisor"
    s = client.post(f"/studio/api/agents/{a['id']}/llm", json={"llm_config_id": None}).get_json()
    assert s["agents"][0]["llm_config_id"] is None
    logout(client)
    register(client, "mallory")
    login(client, "mallory")
    assert client.post(f"/studio/api/agents/{a['id']}/llm", json={"llm_config_id": None}).status_code == 404
    assert client.post("/studio/api/agents", json={"llm_config_id": r["id"]}).status_code == 400
    assert client.post("/studio/api/preview", json={"plant_id": 1}).status_code == 404


def test_pipeline_validate_and_run_from_studio(client, app):
    pid = _setup(client)
    agent = client.post("/studio/api/agents", json={"name": "Planif"}).get_json()["id"]
    stages = [{"type": "plant", "config": {}}, {"type": "agent", "config": {"agent_id": agent, "phase": "plan"}},
              {"type": "vm", "config": {"policy": "fastest"}}, {"type": "checkpoint", "config": {"enabled": True, "eta": 0.02}},
              {"type": "algorithms", "config": {"algorithms": [{"name": "pid_de", "params": {"pop_size": 8, "iterations": 4}}]}},
              {"type": "deploy", "config": {"promote": "if_better", "sign": True}}]
    bad = client.post("/studio/api/pipeline/validate", json={"definition": {"stages": stages[::-1]}}).get_json()
    assert not bad["ok"] and bad["error"]
    assert client.post("/studio/api/pipeline/validate", json={"definition": {"stages": stages}}).get_json()["ok"]
    r = client.post("/studio/api/pipeline/run", json={"plant_id": pid, "name": "Essai", "definition": {"stages": stages}}).get_json()
    assert r["run_id"] and r["run_url"].endswith(f"/runs/{r['run_id']}")
    for _ in range(200):
        d = client.get(r["data_url"]).get_json()
        if d["status"] not in ("queued", "running"):
            break
        time.sleep(0.05)
    assert d["status"] == "done" and d["best"]["law_str"]
    assert any(e["kind"] == "algo_unit" for e in d["events"])
    # rejouer la loi trouvée sur un scénario du Studio
    pv = client.post("/studio/api/preview", json={"plant_id": pid, "scenario": {"duration": 5, "dt": 0.05},
                                                  "laws": [{"source": f"run:{r['run_id']}"}]}).get_json()
    assert pv["runs"][0]["label"].startswith("Pipeline #")
