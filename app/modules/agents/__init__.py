"""Module AGENTS : agents pilotés par LLM qui planifient et révisent une exécution.

- tools.py   : outils que l'agent peut appeler (analyser le plant, choisir les algorithmes,
               la CVM, l'objectif ε, les checkpoints, proposer une loi, demander une relance…) ;
- context.py : état partagé avec le pipeline (le « plan » que les outils modifient) ;
- runner.py  : boucle observation → LLM → outil → résultat, avec garde-fous selon
               le niveau d'autonomie (conseiller / supervisé / autonome).

POINT D'EXTENSION : un nouvel outil = une fonction @tool(...) dans tools.py.
"""
from app.core.module_base import BaseModule


class AgentsModule(BaseModule):
    name = "agents"
    label = "Agents"
    requires = ("auth", "llm", "plants", "algorithms", "checkpoint", "vms")
    url_prefix = "/agents"
    nav = (("Agents", "agents.index", False, "Outils"),)
    schema = """
    CREATE TABLE IF NOT EXISTS agents (
        id            INTEGER PRIMARY KEY AUTOINCREMENT,
        owner_id      INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        name          TEXT NOT NULL,
        llm_config_id INTEGER REFERENCES llm_configs(id) ON DELETE SET NULL,
        role          TEXT NOT NULL,
        instructions  TEXT,
        autonomy      TEXT NOT NULL DEFAULT 'supervised',
        objective     TEXT NOT NULL DEFAULT 'balanced',
        tools         TEXT NOT NULL,
        max_steps     INTEGER NOT NULL DEFAULT 10,
        max_rounds    INTEGER NOT NULL DEFAULT 1,
        created_at    TEXT NOT NULL DEFAULT (datetime('now'))
    );
    """

    def blueprint(self):
        from .routes import bp
        return bp


module = AgentsModule()
