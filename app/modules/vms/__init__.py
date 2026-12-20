"""Module VMS : machines virtuelles de l'edge (section 3.1).

- CVM (Control VM) : calcul et commande d'un plant, caractérisée par MIPS et RAM.
  Une CVM sert une seule requête de plant à la fois.
- SVM (Storage VM)  : stockage des données de commande, des clés privées
  (chiffrées) et des états de checkpoint. Elle ne communique qu'avec les CVM.

Services publics (utilisés par les autres modules) : voir services.py.
"""
from flask import g

from app.core.module_base import BaseModule


class VMsModule(BaseModule):
    name = "vms"
    label = "Infrastructure edge"
    requires = ("auth",)
    url_prefix = "/vms"
    nav = (("Infrastructure", "vms.index", False, "Système"),)
    schema = """
    CREATE TABLE IF NOT EXISTS edges (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        name        TEXT UNIQUE NOT NULL,
        location    TEXT,
        latency_ms  REAL NOT NULL DEFAULT 0,       -- latence plant ↔ edge (aller simple)
        description TEXT,
        created_at  TEXT NOT NULL DEFAULT (datetime('now'))
    );
    CREATE TABLE IF NOT EXISTS cvms (
        id        INTEGER PRIMARY KEY AUTOINCREMENT,
        name      TEXT UNIQUE NOT NULL,
        mips      REAL NOT NULL,
        ram_mb    INTEGER NOT NULL,
        status    TEXT NOT NULL DEFAULT 'free',      -- free | busy | failed
        plant_id  INTEGER,                           -- requête de plant servie
        failures  INTEGER NOT NULL DEFAULT 0,
        edge_id   INTEGER REFERENCES edges(id)
    );
    CREATE TABLE IF NOT EXISTS svms (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        name        TEXT UNIQUE NOT NULL,
        capacity_mb INTEGER NOT NULL,
        edge_id     INTEGER REFERENCES edges(id)
    );
    CREATE TABLE IF NOT EXISTS svm_records (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        svm_id     INTEGER NOT NULL REFERENCES svms(id) ON DELETE CASCADE,
        namespace  TEXT NOT NULL,     -- 'key', 'checkpoint', 'model', ...
        owner_ref  TEXT NOT NULL,     -- ex. 'plant:12', 'experiment:4'
        payload    TEXT NOT NULL,
        size_bytes INTEGER NOT NULL,
        created_at TEXT NOT NULL DEFAULT (datetime('now'))
    );
    CREATE INDEX IF NOT EXISTS ix_svm_records ON svm_records(namespace, owner_ref, id);
    """

    def blueprint(self):
        from .routes import bp
        return bp

    def on_startup(self, app):
        from app.core.db import ensure_columns
        from . import services
        ensure_columns("cvms", {"edge_id": "INTEGER REFERENCES edges(id)"})
        ensure_columns("svms", {"edge_id": "INTEGER REFERENCES edges(id)"})
        services.seed_infrastructure(app.config.get("DEFAULT_CVMS", []), app.config.get("DEFAULT_SVMS", []),
                                     app.config.get("DEFAULT_EDGES", []))

    def dashboard_card(self, user):
        from . import services
        free, total = services.cvm_availability()
        return {"title": "CVM disponibles", "value": f"{free} / {total}", "link": "vms.index"}


module = VMsModule()
