"""Module PLANTS : enregistrement et modélisation des plants (section 3.2).

- enregistrement avec identifiant unique Idp (pseudonyme) et validation de licence / SLA ;
- émission des clés (via le module vms) ;
- dynamique dα/dt = f(α, σ) (équation 2) — registre extensible dans dynamics.py ;
- association du modèle d'apprentissage d'un plant similaire ;
- table des valeurs de référence.
"""
from flask import g

from app.core.module_base import BaseModule


class PlantsModule(BaseModule):
    name = "plants"
    label = "Plants"
    requires = ("auth", "vms", "control_law", "cost")
    url_prefix = "/plants"
    nav_weight = 2
    nav = (("Plants", "plants.index", False),)
    schema = """
    CREATE TABLE IF NOT EXISTS plants (
        id             INTEGER PRIMARY KEY AUTOINCREMENT,
        idp            TEXT UNIQUE NOT NULL,
        owner_id       INTEGER NOT NULL REFERENCES users(id),
        name           TEXT NOT NULL,
        location       TEXT,
        dynamics       TEXT NOT NULL,
        params         TEXT NOT NULL,          -- JSON des paramètres de la dynamique
        reference      REAL NOT NULL,          -- ϑ
        dt             REAL NOT NULL DEFAULT 0.05,
        steps          INTEGER NOT NULL DEFAULT 200,   -- K pas de l'horizon (éq. 5)
        noise          REAL NOT NULL DEFAULT 0.0,      -- bruit de mesure capteurs
        license_key    TEXT NOT NULL,
        public_key     TEXT NOT NULL,
        learning_model TEXT,                   -- loi de commande associée (JSON d'arbre)
        model_source   TEXT,                   -- origine du modèle (plant similaire / GP)
        edge_id        INTEGER,                -- serveur edge de rattachement (vms.edges)
        actuators      TEXT NOT NULL DEFAULT '[]',  -- chaîne d'actionneurs [{type, params}]
        created_at     TEXT NOT NULL DEFAULT (datetime('now'))
    );
    """

    def blueprint(self):
        from .routes import bp
        return bp

    def init_app(self, app):
        from app.modules.vms import services as vms
        from . import repository
        vms.EDGE_MEMBERS.append(repository.members_by_edge)

    def on_startup(self, app):
        from app.core.db import ensure_columns
        ensure_columns("plants", {"edge_id": "INTEGER", "actuators": "TEXT NOT NULL DEFAULT '[]'"})
        from app.core.db import get_db
        db = get_db()   # plants d'une version précédente : rattachés au premier edge
        db.execute("UPDATE plants SET edge_id = (SELECT MIN(id) FROM edges) WHERE edge_id IS NULL")
        db.commit()

    def dashboard_card(self, user):
        from . import repository
        return {"title": "Mes plants" if user["role"] != "admin" else "Plants (tous)",
                "value": repository.count_for(user), "link": "plants.index"}


module = PlantsModule()
