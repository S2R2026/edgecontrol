"""Module AUTH : comptes utilisateurs, rôles (admin / operator), session.

Le premier compte créé devient administrateur.
"""
from app.core.module_base import BaseModule


class AuthModule(BaseModule):
    name = "auth"
    label = "Utilisateurs"
    url_prefix = "/auth"
    nav = (("Utilisateurs", "auth.users", True, "Système"),)
    schema = """
    CREATE TABLE IF NOT EXISTS users (
        id            INTEGER PRIMARY KEY AUTOINCREMENT,
        username      TEXT UNIQUE NOT NULL,
        email         TEXT,
        password_hash TEXT NOT NULL,
        role          TEXT NOT NULL DEFAULT 'operator',
        created_at    TEXT NOT NULL DEFAULT (datetime('now'))
    );
    """

    def blueprint(self):
        from .routes import bp
        return bp

    def init_app(self, app):
        from . import routes
        app.before_request(routes.load_current_user)


module = AuthModule()
