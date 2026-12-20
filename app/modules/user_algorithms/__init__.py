"""Module USER_ALGORITHMS : algorithmes personnalisés des utilisateurs.

Trois façons d'apporter son propre algorithme, toutes utilisables dans les pipelines
et par les agents sous le nom « user:<id> » :

- template      : une famille de lois paramétrée, ex. « {kp}*e + {ki}*ie + {a}*sin(a0) »,
                  dont les paramètres sont optimisés par évolution différentielle ;
- external_api  : un service HTTP de l'utilisateur qui propose des lois (protocole edge-algo/1) ;
- python        : un script Python téléversé, exécuté dans un sous-processus limité
                  (désactivé par défaut, réservé aux administrateurs).

Le protocole est décrit dans protocol.py ; des exemples sont dans examples/.
"""
from app.core.module_base import BaseModule


class UserAlgorithmsModule(BaseModule):
    name = "user_algorithms"
    label = "Mes algorithmes"
    requires = ("auth", "vms", "plants", "algorithms")
    url_prefix = "/my-algorithms"
    nav = (("Mes algorithmes", "user_algorithms.index", False, "Outils"),)
    schema = """
    CREATE TABLE IF NOT EXISTS user_algorithms (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        owner_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        name        TEXT NOT NULL,
        kind        TEXT NOT NULL,          -- template | external_api | python
        description TEXT,
        spec        TEXT NOT NULL,          -- JSON : modèle et paramètres, URL, paramètres statiques
        secret_enc  TEXT,                   -- jeton d'API chiffré (external_api)
        code        TEXT,                   -- source Python (python)
        last_test   TEXT,                   -- JSON du dernier essai
        created_at  TEXT NOT NULL DEFAULT (datetime('now')),
        updated_at  TEXT NOT NULL DEFAULT (datetime('now'))
    );
    """

    def blueprint(self):
        from .routes import bp
        return bp

    def init_app(self, app):
        from app.modules.algorithms import RESOLVERS
        from .services import UserAlgorithmSource
        RESOLVERS.register("user", UserAlgorithmSource())

    def dashboard_card(self, user):
        from . import services
        return {"title": "Mes algorithmes", "value": len(services.list_for(user["id"])), "link": "user_algorithms.index"}


module = UserAlgorithmsModule()
