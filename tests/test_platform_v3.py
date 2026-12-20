"""Tests : algorithmes personnalisés, scénarios et campagnes, images et outils du simulateur."""
import io
import json
import threading
import time
import zlib
import struct
from http.server import HTTPServer

import pytest

from conftest import PLANT_FORM, logout, register

ARM = {**PLANT_FORM, "name": "Bras", "dynamics": "mass_spring", "param_m": "1", "param_k": "2", "param_c": "0.3",
       "steps": "150"}
TEMPLATE = {"kind": "template", "name": "PID amorti", "template": "{kp}*e + {ki}*ie + {kd}*de - {c}*a1",
            "params_text": "kp 0 20 4\nki 0 10 1\nkd 0 5\nc 0 5"}


def flashes(r):
    import re
    return re.findall(r'class="flash ([a-z]+)">([^<]*)', r.get_data(as_text=True))


@pytest.fixture
def api_server():
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app", "modules", "user_algorithms", "examples"))
    import external_api_server as ex
    srv = HTTPServer(("127.0.0.1", 0), ex.Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}/propose"
    srv.shutdown()


# ---------------------------------------------------------------- algorithmes personnalisés
def test_template_algorithm_validation_and_run(client, app):
    register(client, "alice")
    client.post("/plants/new", data=ARM)
    r = client.post("/my-algorithms/save", data={**TEMPLATE, "template": "{kp}*e + {zz}"}, follow_redirects=True)
    assert ("danger", "Paramètres utilisés mais non déclarés : zz") in flashes(r)
    r = client.post("/my-algorithms/save", data={**TEMPLATE, "params_text": "kp 5 1"}, follow_redirects=True)
    assert any(k == "danger" for k, _ in flashes(r))
    client.post("/my-algorithms/save", data=TEMPLATE)
    r = client.post("/my-algorithms/1/test", data={"plant_id": "1", "iterations": "5"}, follow_redirects=True)
    assert any(k == "success" and "Essai terminé" in m for k, m in flashes(r))


def test_template_upload_json(client):
    register(client, "alice")
    with open("app/modules/user_algorithms/examples/template_pid_feedforward.json", "rb") as f:
        r = client.post("/my-algorithms/save", data={"kind": "template", "file": (io.BytesIO(f.read()), "t.json")},
                        content_type="multipart/form-data", follow_redirects=True)
    assert ("success", "Algorithme enregistré : utilisable dans les pipelines sous « user:1 ».") in flashes(r)


def test_external_api_algorithm(client, app, api_server):
    register(client, "alice")
    client.post("/plants/new", data=ARM)
    client.post("/my-algorithms/save", data={"kind": "external_api", "name": "api", "url": api_server, "token": "x"})
    with app.app_context():
        from app.core.db import query
        assert "x" != query("SELECT secret_enc FROM user_algorithms", one=True)["secret_enc"]
    r = client.post("/my-algorithms/1/test", data={"plant_id": "1", "iterations": "4"}, follow_redirects=True)
    assert any(k == "success" for k, _ in flashes(r))
    with app.app_context():
        from app.core.db import query
        t = json.loads(query("SELECT last_test FROM user_algorithms", one=True)["last_test"])
        assert t["evaluations"] > 4 and not any("échec" in m for m in t["log"])


def test_ssrf_guard_blocks_private_addresses(client, app, api_server):
    register(client, "alice")
    client.post("/plants/new", data=ARM)
    client.post("/my-algorithms/save", data={"kind": "external_api", "name": "api", "url": api_server})
    app.config["ALLOW_PRIVATE_ALGO_URLS"] = False
    client.post("/my-algorithms/1/test", data={"plant_id": "1", "iterations": "3"})
    with app.app_context():
        from app.core.db import query
        log = json.loads(query("SELECT last_test FROM user_algorithms", one=True)["last_test"])["log"]
        assert any("Adresse interne refusée" in m for m in log)


def test_python_algorithm_is_admin_only_and_sandboxed(client, app):
    register(client, "admin")
    client.post("/plants/new", data=ARM)
    code = open("app/modules/user_algorithms/examples/plugin_example.py").read()
    client.post("/my-algorithms/save", data={"kind": "python", "name": "py", "code": code})
    r = client.post("/my-algorithms/1/test", data={"plant_id": "1", "iterations": "3"}, follow_redirects=True)
    assert any(k == "success" for k, _ in flashes(r))
    bad = "import time\ndef propose(request):\n    while True: pass\n"
    client.post("/my-algorithms/save", data={"kind": "python", "name": "boucle", "code": bad})
    with app.app_context():
        from app.modules.user_algorithms import protocol
        with pytest.raises(protocol.ProtocolError):
            protocol.call_python(bad, {"n": 1}, timeout=2)
    logout(client)
    register(client, "bob")                                   # opérateur : refusé
    r = client.post("/my-algorithms/save", data={"kind": "python", "name": "x", "code": code}, follow_redirects=True)
    assert any(k == "danger" and "Python" in m for k, m in flashes(r))


def test_user_algorithm_in_pipeline_and_isolation(client, app):
    register(client, "alice")
    client.post("/plants/new", data=ARM)
    client.post("/my-algorithms/save", data=TEMPLATE)
    d = {"stages": [{"type": "vm", "config": {"policy": "fastest"}},
                    {"type": "algorithms", "config": {"algorithms": [{"name": "user:1", "params": {"iterations": 8}},
                                                                     {"name": "pid_de", "params": {"iterations": 8}}]}},
                    {"type": "deploy", "config": {"promote": "if_better", "sign": True}}]}
    r = client.post("/pipelines/new", data={"name": "p", "plant_id": "1", "definition": json.dumps(d)})
    assert r.status_code == 302
    client.post("/pipelines/1/run")
    for _ in range(100):
        out = client.get("/pipelines/runs/1/data").get_json()
        if out["status"] in ("done", "failed"):
            break
        time.sleep(0.1)
    assert out["status"] == "done", out["error"]
    assert {r["algorithm"] for r in out["results"]} == {"user:1", "pid_de"}
    assert "user:1" in client.get("/pipelines/new").get_data(as_text=True)
    logout(client)
    register(client, "bob")
    client.post("/plants/new", data=ARM)
    r = client.post("/pipelines/new", data={"name": "x", "plant_id": "2", "definition": json.dumps(d)})
    assert "non autorisé" in r.get_data(as_text=True)


# ---------------------------------------------------------------- scénarios
def _campaign(client, laws=("none",), exprs=("6*e + 2*ie - 2*a1", "2*e"), scenarios=None):
    from app.modules.scenarios.catalog import SCENARIOS
    data = {"plant_id": "1", "laws": list(laws), "scenarios": scenarios or SCENARIOS.names(), "name": "c"}
    for i, e in enumerate(exprs, 1):
        data[f"expr{i}"] = e
    r = client.post("/scenarios/campaigns/new", data=data)
    cid = int(r.headers["Location"].rsplit("/", 1)[1])
    for _ in range(200):
        d = client.get(f"/scenarios/campaigns/{cid}/data").get_json()
        if d["status"] in ("done", "failed"):
            return cid, d
        time.sleep(0.05)
    raise AssertionError("timeout")


def test_campaign_runs_all_predefined_scenarios(client):
    register(client, "alice")
    client.post("/plants/new", data=ARM)
    assert client.get("/scenarios/").status_code == 200
    cid, d = _campaign(client)
    assert d["status"] == "done", d["error"]
    res = d["results"]
    from app.modules.scenarios.catalog import SCENARIOS
    expected = sum(len(["none", "a", "b"]) * s.repetitions for _, s in SCENARIOS.items())
    assert d["total"] == expected
    top = res["ranking"][0]
    assert top["label"] == "Loi saisie 1" and top["score"] > 80
    open_loop = next(r for r in res["ranking"] if r["label"].startswith("Boucle ouverte"))
    assert open_loop["score"] == 0 and open_loop["failed"] == len(SCENARIOS.names())
    noise_cell = res["cells"][f"1|{SCENARIOS.names().index('noise')}"]
    assert noise_cell["runs"] == 5 and noise_cell["std"]["ise"] is not None
    assert client.get(f"/scenarios/campaigns/{cid}").status_code == 200
    csv = client.get(f"/scenarios/campaigns/{cid}/export.csv").get_data(as_text=True)
    assert csv.splitlines()[0].startswith("loi,scenario,score") and len(csv.splitlines()) == 1 + 3 * len(SCENARIOS.names())


def test_custom_scenarios_form_and_api(client):
    register(client, "alice")
    client.post("/plants/new", data=ARM)
    r = client.post("/scenarios/save", data={"name": "Coupure", "duration": "8", "reference": "1",
                                             "failures": "3 1.5\n5 0.5", "disturbances": "2 -0.3",
                                             "measures": ["iae", "failure_drift"]}, follow_redirects=True)
    assert ("success", "Scénario enregistré.") in flashes(r)
    r = client.post("/scenarios/api/save", json={"name": "Depuis le simulateur",
                                                  "scenario": {"duration": 6, "ref_steps": [{"t": 2, "value": 2}]}})
    assert r.get_json()["id"] == "user:2"
    opts = client.get("/scenarios/api/list?plant_id=1").get_json()["scenarios"]
    custom = [o for o in opts if o["id"] == "user:1"][0]
    assert custom["definition"]["failures"] == [{"t": 3.0, "duration": 1.5}, {"t": 5.0, "duration": 0.5}]
    assert client.post("/scenarios/api/save", json={"scenario": {"duration": 1e5}}).status_code == 400
    cid, d = _campaign(client, laws=(), exprs=("6*e + 2*ie - 2*a1",), scenarios=["user:1", "user:2", "step"])
    assert d["status"] == "done" and len(d["results"]["cells"]) == 3


def test_campaign_isolation(client):
    register(client, "alice")
    client.post("/plants/new", data=ARM)
    cid, _ = _campaign(client, scenarios=["step"])
    logout(client)
    register(client, "bob")
    assert client.get(f"/scenarios/campaigns/{cid}").status_code == 403
    assert client.get(f"/scenarios/campaigns/{cid}/data").status_code == 403
    assert client.get("/scenarios/api/list?plant_id=1").get_json()["scenarios"] == []


# ---------------------------------------------------------------- images et simulateur
def _png():
    raw = b"\x00\xff\x00\x00"
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def test_simulator_images(client):
    register(client, "alice")
    r = client.post("/simulator/images", data={"image": (io.BytesIO(_png()), "atelier.png"), "name": "Atelier"},
                    content_type="multipart/form-data", follow_redirects=True)
    assert any(k == "success" for k, _ in flashes(r))
    img = client.get("/simulator/images/1")
    assert img.status_code == 200 and img.mimetype == "image/png" and img.headers["X-Content-Type-Options"] == "nosniff"
    svg = b'<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>'
    r = client.post("/simulator/images", data={"image": (io.BytesIO(svg), "x.png")},
                    content_type="multipart/form-data", follow_redirects=True)
    assert any(k == "danger" and "Format non reconnu" in m for k, m in flashes(r))
    assert "Image : Atelier" in client.get("/simulator/").get_data(as_text=True)
    logout(client)
    register(client, "bob")
    assert client.get("/simulator/images/1").status_code == 404
    assert client.post("/simulator/images/1/delete").status_code == 404


def test_simulator_page_accepts_scenario_and_expression(client):
    register(client, "alice")
    client.post("/plants/new", data=ARM)
    html = client.get("/simulator/?plant_id=1&scenario=cvm_short&expr_a=5*e").get_data(as_text=True)
    assert '"cvm_short"' in html and '"5*e"' in html
    assert client.get("/simulator/static/scenes/factory.svg").status_code == 200
    for url in ["/my-algorithms/", "/scenarios/", "/my-algorithms/examples/external_api_server.py"]:
        assert client.get(url).status_code == 200, url
