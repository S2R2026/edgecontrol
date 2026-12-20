import os
import sys

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app  # noqa: E402
from config import TestConfig  # noqa: E402


@pytest.fixture
def app(tmp_path):
    class Cfg(TestConfig):
        DATABASE = str(tmp_path / "test.db")
    return create_app(Cfg)


@pytest.fixture
def client(app):
    return app.test_client()


def register(client, username, password="secret123"):
    return client.post("/auth/register", data={"username": username, "password": password}, follow_redirects=True)


def login(client, username, password="secret123"):
    return client.post("/auth/login", data={"username": username, "password": password}, follow_redirects=True)


def logout(client):
    return client.post("/auth/logout", follow_redirects=True)


PLANT_FORM = {
    "name": "Four 1", "location": "Lyon", "license_key": "ABCD-1234-EFGH-5678", "sla": "on",
    "dynamics": "first_order", "param_tau": "1.0", "param_gain": "2.0",
    "reference": "1.0", "steps": "100", "dt": "0.05", "noise": "0.0",
}
