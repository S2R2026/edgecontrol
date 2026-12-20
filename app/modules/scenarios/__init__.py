"""Module SCENARIOS : scénarios expérimentaux et campagnes de comparaison.

- catalog.py : scénarios prédéfinis (suivi, rejet de perturbation, bruit, pannes de CVM,
               saturation, stress combiné), chacun avec les indicateurs qu'il mesure ;
- metrics.py : indicateurs propres aux scénarios (temps de récupération, dérive pendant
               une panne, broutement de la commande…) ;
- engine.py  : campagne = plusieurs lois × plusieurs scénarios × répétitions (graines de bruit),
               puis normalisation des indicateurs en scores 0–100 et classement.

POINT D'EXTENSION : un scénario prédéfini = une fonction @scenario(...) dans catalog.py.
"""
from app.core.module_base import BaseModule


class ScenariosModule(BaseModule):
    name = "scenarios"
    label = "Scénarios"
    requires = ("auth", "plants", "control_law", "cost", "simulator")
    url_prefix = "/scenarios"
    nav = (("Scénarios", "scenarios.index", False),)
    schema = """
    CREATE TABLE IF NOT EXISTS user_scenarios (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        owner_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        name        TEXT NOT NULL,
        description TEXT,
        definition  TEXT NOT NULL,
        created_at  TEXT NOT NULL DEFAULT (datetime('now'))
    );
    CREATE TABLE IF NOT EXISTS campaigns (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        owner_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        plant_id    INTEGER NOT NULL REFERENCES plants(id),
        name        TEXT NOT NULL,
        definition  TEXT NOT NULL,      -- lois (arbres figés), scénarios, répétitions
        status      TEXT NOT NULL DEFAULT 'queued',
        progress    INTEGER NOT NULL DEFAULT 0,
        total       INTEGER NOT NULL DEFAULT 0,
        results     TEXT,
        error       TEXT,
        created_at  TEXT NOT NULL DEFAULT (datetime('now')),
        finished_at TEXT
    );
    """

    def blueprint(self):
        from .routes import bp
        return bp

    def on_startup(self, app):
        from app.core.db import get_db
        c = get_db()
        c.execute("UPDATE campaigns SET status = 'interrupted' WHERE status IN ('queued', 'running')")
        c.commit()

    def dashboard_card(self, user):
        from . import repository
        return {"title": "Campagnes de scénarios", "value": repository.count_campaigns(user), "link": "scenarios.index"}


module = ScenariosModule()
