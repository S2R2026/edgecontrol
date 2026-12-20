"""État de la campagne : resultats_tests/etat_tests.json.

États possibles : « à faire », « en cours », « terminé », « échec ».
Un test « en cours » dont le processus a été interrompu reste « en cours » jusqu'au prochain lancement
(run_all le relance) ; status_tests le signale.
"""
import json
import os
import tempfile
from datetime import datetime

from .common import results_dir

TODO, RUNNING, DONE, FAILED = "à faire", "en cours", "terminé", "échec"


def status_path():
    return results_dir() / "etat_tests.json"


def now():
    return datetime.now().isoformat(timespec="seconds")


def load():
    p = status_path()
    if not p.exists():
        return {"profile": None, "initialized": None, "tests": {}}
    return json.loads(p.read_text(encoding="utf-8"))


def save(st):
    p = status_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=p.parent, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(st, f, indent=2, ensure_ascii=False)
    os.replace(tmp, p)  # écriture atomique


def blank():
    return {"state": TODO, "started": None, "finished": None, "duration_s": None,
            "profile": None, "verdict": None, "headline": None, "error": None}


def init(catalog, profile, keep=False):
    """Met chaque test à « à faire ». keep=True conserve les tests déjà terminés et n'ajoute que les nouveaux."""
    old = load()["tests"] if keep else {}
    st = {"profile": profile, "initialized": now(), "tests": {}}
    for spec in catalog:
        prev = old.get(spec.id)
        st["tests"][spec.id] = prev if prev and prev.get("state") == DONE else blank()
    save(st)
    return st


def update(test_id, **fields):
    st = load()
    st["tests"].setdefault(test_id, {})
    st["tests"][test_id].update(fields)
    save(st)
    return st
