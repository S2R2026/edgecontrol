"""Module LLM : choix du modèle de langage utilisé par les agents et la recherche guidée.

- providers.py : fournisseurs (Claude/Anthropic, compatible OpenAI, Ollama local, et
  « local-sim » : un simulateur déterministe hors-ligne, utilisable sans clé ni réseau) ;
- services.py  : configurations par utilisateur (clé API chiffrée), client unifié
  complete() / complete_json(), journal des appels.

POINT D'EXTENSION : un nouveau fournisseur = une classe @PROVIDERS.register dans providers.py.
"""
from app.core.module_base import BaseModule


class LLMModule(BaseModule):
    name = "llm"
    label = "Modèles de langage"
    requires = ("auth", "vms")
    url_prefix = "/llm"
    nav = (("LLM", "llm.index", False, "Outils"),)
    schema = """
    CREATE TABLE IF NOT EXISTS llm_configs (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        owner_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        name        TEXT NOT NULL,
        provider    TEXT NOT NULL,
        model       TEXT NOT NULL,
        base_url    TEXT,
        api_key_enc TEXT,
        temperature REAL NOT NULL DEFAULT 0.2,
        max_tokens  INTEGER NOT NULL DEFAULT 1024,
        timeout_s   INTEGER NOT NULL DEFAULT 60,
        created_at  TEXT NOT NULL DEFAULT (datetime('now'))
    );
    CREATE TABLE IF NOT EXISTS llm_calls (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        config_id  INTEGER,
        owner_id   INTEGER,
        provider   TEXT NOT NULL,
        model      TEXT NOT NULL,
        purpose    TEXT,
        latency_ms INTEGER,
        ok         INTEGER NOT NULL,
        error      TEXT,
        created_at TEXT NOT NULL DEFAULT (datetime('now'))
    );
    """

    def blueprint(self):
        from .routes import bp
        return bp


module = LLMModule()
