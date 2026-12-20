"""Module PIPELINES : orchestration complète LLM → Agent → Algorithme → VM → Checkpoint → Plant.

Un pipeline est une suite ordonnée d'étapes configurables (stages.py) :
    plant      analyse du comportement
    agent      un agent LLM planifie (phase plan) ou révise (phase review)
    vm         sélection et réservation de la CVM
    checkpoint paramètres de tolérance aux pannes
    algorithms un ou plusieurs algorithmes exécutés et comparés sur la CVM, avec checkpoints SVM
    deploy     choix de la meilleure loi, signature, association au plant
Les étapes partagent un « plan » (agents.context.AgentContext) : les agents le modifient,
les étapes d'exécution le lisent. Chaque exécution est journalisée et suivie en direct.

POINT D'EXTENSION : un nouveau type d'étape = une classe @STAGES.register dans stages.py.
"""
from app.core.module_base import BaseModule


class PipelinesModule(BaseModule):
    name = "pipelines"
    label = "Pipelines"
    requires = ("auth", "vms", "plants", "algorithms", "checkpoint", "llm", "agents")
    url_prefix = "/pipelines"
    nav = (("Pipelines", "pipelines.index", False),)
    schema = """
    CREATE TABLE IF NOT EXISTS pipelines (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        owner_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        plant_id    INTEGER NOT NULL REFERENCES plants(id),
        name        TEXT NOT NULL,
        definition  TEXT NOT NULL,
        created_at  TEXT NOT NULL DEFAULT (datetime('now')),
        updated_at  TEXT NOT NULL DEFAULT (datetime('now'))
    );
    CREATE TABLE IF NOT EXISTS pipeline_runs (
        id           INTEGER PRIMARY KEY AUTOINCREMENT,
        pipeline_id  INTEGER NOT NULL REFERENCES pipelines(id) ON DELETE CASCADE,
        owner_id     INTEGER NOT NULL REFERENCES users(id),
        plant_id     INTEGER NOT NULL REFERENCES plants(id),
        definition   TEXT NOT NULL,              -- copie figée de la définition
        status       TEXT NOT NULL DEFAULT 'queued',
        cvm_id       INTEGER REFERENCES cvms(id),
        stages_state TEXT NOT NULL,              -- [{status, summary}] par étape
        plan         TEXT,
        results      TEXT,
        best         TEXT,
        signature    TEXT,
        error        TEXT,
        created_at   TEXT NOT NULL DEFAULT (datetime('now')),
        finished_at  TEXT
    );
    CREATE TABLE IF NOT EXISTS pipeline_events (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        run_id      INTEGER NOT NULL REFERENCES pipeline_runs(id) ON DELETE CASCADE,
        stage_index INTEGER,
        kind        TEXT NOT NULL,
        payload     TEXT NOT NULL,
        created_at  TEXT NOT NULL DEFAULT (datetime('now'))
    );
    CREATE INDEX IF NOT EXISTS ix_pipeline_events ON pipeline_events(run_id, id);
    """

    def blueprint(self):
        from .routes import bp
        return bp

    def on_startup(self, app):
        from . import repository
        repository.mark_interrupted()

    def dashboard_card(self, user):
        from . import repository
        return {"title": "Pipelines", "value": repository.count_for(user), "link": "pipelines.index"}


module = PipelinesModule()
