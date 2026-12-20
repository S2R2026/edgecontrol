"""Tests de l'application web : multi-utilisateur, isolation, parcours complet."""
import json
import time

from conftest import PLANT_FORM, login, logout, register


def test_first_user_is_admin_then_operator(client, app):
    register(client, "alice")
    logout(client)
    register(client, "bob")
    with app.app_context():
        from app.modules.auth import repository as r
        assert r.by_username("alice")["role"] == "admin"
        assert r.by_username("bob")["role"] == "operator"


def test_pages_require_login(client):
    for url in ["/", "/plants/", "/experiments/", "/vms/", "/checkpoint/"]:
        assert client.get(url).status_code == 302


def test_invalid_license_rejected(client):
    register(client, "alice")
    r = client.post("/plants/new", data={**PLANT_FORM, "license_key": "bad"}, follow_redirects=True)
    assert "Licence invalide" in r.get_data(as_text=True)


def test_plant_registration_issues_key_and_stores_it_in_svm(client, app):
    register(client, "alice")
    r = client.post("/plants/new", data=PLANT_FORM)
    html = r.get_data(as_text=True)
    assert "BEGIN PRIVATE KEY" in html
    with app.app_context():
        from app.core.db import query
        row = query("SELECT * FROM svm_records WHERE namespace = 'key'", one=True)
        assert row is not None and "PRIVATE KEY" not in row["payload"]  # chiffrée


def test_users_are_isolated(client):
    register(client, "alice")
    logout(client)
    register(client, "bob")
    client.post("/plants/new", data=PLANT_FORM)
    logout(client)
    register(client, "carol")
    assert client.get("/plants/1").status_code == 403
    assert "Four 1" not in client.get("/plants/").get_data(as_text=True)
    logout(client)
    login(client, "alice")  # admin voit tout
    assert client.get("/plants/1").status_code == 200


def test_operator_cannot_manage_infrastructure(client):
    register(client, "alice")
    logout(client)
    register(client, "bob")
    assert client.post("/vms/cvm", data={"name": "X", "mips": "1", "ram_mb": "1"}).status_code == 403
    assert client.get("/auth/users").status_code == 403


def test_full_experiment_flow(client, app):
    register(client, "alice")
    client.post("/plants/new", data=PLANT_FORM)
    r = client.post("/experiments/new", data={
        "plant_id": "1", "cost_fn": "quadratic", "epsilon": "0.01", "task_length": "60000",
        "pop_size": "16", "max_generations": "8", "init_depth": "3", "max_depth": "6",
        "eta": "0.15", "phi_c": "0.2", "interval": "0", "p_rollback": "0.8",
        "rollback_cost": "0.3", "restart_cost": "1", "ckpt_enabled": "on",
    })
    assert r.status_code == 302
    for _ in range(120):
        d = client.get("/experiments/1/data").get_json()
        if d["status"] not in ("queued", "running"):
            break
        time.sleep(0.25)
    assert d["status"] == "done", d.get("error")
    assert d["best_law"] and d["trajectory"] and d["stats"]["checkpoints"] >= 1
    with app.app_context():
        from app.core.db import query
        exp = query("SELECT * FROM experiments WHERE id = 1", one=True)
        assert exp["signature"]
        assert query("SELECT status FROM cvms WHERE id = ?", (exp["cvm_id"],), one=True)["status"] == "free"
        plant = query("SELECT * FROM plants WHERE id = 1", one=True)
        assert plant["learning_model"] and "GP" in plant["model_source"]

    # un nouveau plant du même type hérite du modèle appris
    r = client.post("/plants/new", data={**PLANT_FORM, "name": "Four 2"}, follow_redirects=True)
    with app.app_context():
        from app.core.db import query
        p2 = query("SELECT * FROM plants WHERE name = 'Four 2'", one=True)
        assert p2["learning_model"] and p2["model_source"].startswith("hérité")
    assert client.get("/plants/2").status_code == 200
    assert client.get("/experiments/1").status_code == 200


def test_checkpoint_calculator(client):
    register(client, "alice")
    r = client.post("/checkpoint/", data={"lg": "60000", "mips": "2000", "units": "30", "eta": "0.02",
                                          "phi_c": "0.5", "p_rollback": "0.9", "rollback_cost": "0.5",
                                          "restart_cost": "2"})
    assert r.status_code == 200 and "K optimal" in r.get_data(as_text=True)


def test_module_dependency_check(tmp_path):
    import pytest
    from app import create_app
    from app.core.module_loader import ModuleError
    from config import TestConfig

    class Cfg(TestConfig):
        DATABASE = str(tmp_path / "x.db")
        ENABLED_MODULES = ["auth", "experiments"]
    with pytest.raises(ModuleError):
        create_app(Cfg)


def test_experiment_with_hybrid_variant(client, app):
    register(client, "alice")
    client.post("/plants/new", data=PLANT_FORM)
    assert "Variante de GP" in client.get("/experiments/new").get_data(as_text=True)
    form = {"plant_id": "1", "cost_fn": "quadratic", "epsilon": "0.01", "task_length": "60000",
            "pop_size": "12", "max_generations": "5", "init_depth": "3", "max_depth": "6",
            "eta": "0.15", "phi_c": "0.2", "interval": "0", "p_rollback": "0.8",
            "rollback_cost": "0.3", "restart_cost": "1", "ckpt_enabled": "on"}
    for i, variant in enumerate(["hybrid", "cbl"], start=1):   # le 2e profite de la loi apprise du 1er (CBL)
        assert client.post("/experiments/new", data={**form, "variant": variant}).status_code == 302
        for _ in range(200):
            d = client.get(f"/experiments/{i}/data").get_json()
            if d["status"] not in ("queued", "running"):
                break
            time.sleep(0.25)
        assert d["status"] == "done", d.get("error")
    with app.app_context():
        from app.core.db import query
        assert json.loads(query("SELECT gp_params FROM experiments WHERE id = 2", one=True)["gp_params"])["variant"] == "cbl"
