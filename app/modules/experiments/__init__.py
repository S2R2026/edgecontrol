"""Module EXPERIMENTS : exécution de la solution proposée (section 4, figure 4).

Une expérience = apprendre par GP la loi de commande d'un plant, sur une CVM
allouée, avec checkpoints de l'état GP en SVM et injection de pannes CVM.
Les expériences tournent en tâche de fond : plusieurs utilisateurs en parallèle.
"""
from app.core.module_base import BaseModule


class ExperimentsModule(BaseModule):
    name = "experiments"
    label = "Expériences"
    requires = ("auth", "vms", "plants", "gp", "checkpoint", "cost")
    url_prefix = "/experiments"
    nav = (("Expériences", "experiments.index", False, "Outils"),)
    schema = """
    CREATE TABLE IF NOT EXISTS experiments (
        id           INTEGER PRIMARY KEY AUTOINCREMENT,
        owner_id     INTEGER NOT NULL REFERENCES users(id),
        plant_id     INTEGER NOT NULL REFERENCES plants(id),
        cvm_id       INTEGER REFERENCES cvms(id),
        status       TEXT NOT NULL DEFAULT 'queued',  -- queued|running|done|failed|cancelled|interrupted
        cost_fn      TEXT NOT NULL,
        epsilon      REAL NOT NULL,                   -- ε de l'équation (3)
        task_length  REAL NOT NULL,                   -- lg (millions d'instructions)
        gp_params    TEXT NOT NULL,
        ckpt_params  TEXT NOT NULL,
        best_cost    REAL,
        best_law     TEXT,                            -- JSON de l'arbre
        best_law_str TEXT,
        stop_reason  TEXT,
        stats        TEXT,                            -- statistiques checkpoint (JSON)
        trajectory   TEXT,                            -- α, σ de la meilleure loi (JSON)
        signature    TEXT,                            -- commande signée avec la clé du plant
        error        TEXT,
        created_at   TEXT NOT NULL DEFAULT (datetime('now')),
        finished_at  TEXT
    );
    CREATE TABLE IF NOT EXISTS experiment_generations (
        experiment_id INTEGER NOT NULL REFERENCES experiments(id) ON DELETE CASCADE,
        generation    INTEGER NOT NULL,
        best          REAL,
        mean          REAL,
        best_law      TEXT,
        PRIMARY KEY (experiment_id, generation)
    );
    CREATE TABLE IF NOT EXISTS experiment_events (
        id            INTEGER PRIMARY KEY AUTOINCREMENT,
        experiment_id INTEGER NOT NULL REFERENCES experiments(id) ON DELETE CASCADE,
        kind          TEXT NOT NULL,        -- checkpoint | failure | rollback | restart
        sim_time      REAL NOT NULL,
        detail        TEXT
    );
    """

    def blueprint(self):
        from .routes import bp
        return bp

    def on_startup(self, app):
        from . import repository
        repository.mark_interrupted()

    def dashboard_card(self, user):
        from . import repository
        return {"title": "Expériences en cours", "value": repository.count_running(user),
                "link": "experiments.index"}


module = ExperimentsModule()
