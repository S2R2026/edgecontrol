"""Module FORMULES : formules existantes et formules d'utilisateurs, sous cinq formes.

    loi de commande   σ = C(α)                       → simulateur, campagnes, aperçus
    coût θ            θα et θσ par pas               → expériences, pipelines, agents
    dynamique         a0' = …, a1' = …               → nouveau type de plant
    indicateur        valeur par pas + agrégation    → scénarios, campagnes, simulateur
    actionneur        y = f(u, y_précédent, …)       → chaîne d'actionneurs des plants

Les expressions passent par un compilateur à liste blanche (expr.py) : aucune exécution de
code arbitraire. Le module s'inscrit dans les points d'extension des autres modules au
démarrage (init_app) ; il ne modifie aucune de leurs tables.
"""
from app.core.module_base import BaseModule


class FormulasModule(BaseModule):
    name = "formulas"
    label = "Formules"
    requires = ("auth", "control_law", "cost", "plants", "simulator", "scenarios")
    url_prefix = "/formulas"
    nav = (("Formules", "formulas.index", False, "Outils"),)
    schema = """
    CREATE TABLE IF NOT EXISTS user_formulas (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        owner_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        kind        TEXT NOT NULL,          -- law | cost | dynamics | metric | actuator
        name        TEXT NOT NULL,
        description TEXT,
        spec        TEXT NOT NULL,          -- forme validée (JSON)
        raw         TEXT NOT NULL,          -- texte saisi (JSON), pour la modification
        created_at  TEXT NOT NULL DEFAULT (datetime('now')),
        updated_at  TEXT NOT NULL DEFAULT (datetime('now'))
    );
    CREATE INDEX IF NOT EXISTS ix_user_formulas ON user_formulas(owner_id, kind);
    """

    def blueprint(self):
        from .routes import bp
        return bp

    def init_app(self, app):
        from app.modules.cost import COST_RESOLVERS
        from app.modules.plants.actuators import ACT_RESOLVERS
        from app.modules.plants.dynamics import DYN_RESOLVERS
        from app.modules.simulator.metrics import EXTRA
        from app.modules.simulator.services import LAW_SOURCES
        from . import services as s
        COST_RESOLVERS.register("user", s.CostSource())
        DYN_RESOLVERS.register("user", s.DynamicsSource())
        ACT_RESOLVERS.register("user", s.ActuatorSource())
        EXTRA.register("user", s.MetricSource())
        LAW_SOURCES.register("formula", s.LawSource())
        LAW_SOURCES.register("lib", s.LibrarySource())

    def dashboard_card(self, user):
        from app.core.db import get_db
        n = get_db().execute("SELECT COUNT(*) FROM user_formulas WHERE owner_id = ?", (user["id"],)).fetchone()[0]
        return {"title": "Mes formules", "value": n, "link": "formulas.index"}


module = FormulasModule()
