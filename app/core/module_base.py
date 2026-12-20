"""Contrat commun à tous les modules.

Un module est un paquet dans app/modules/<nom>/ dont le __init__.py expose :

    module = MonModule()

avec MonModule(BaseModule). Tout ce qui concerne la fonctionnalité (modèles,
services, routes, templates, schéma SQL) reste dans ce paquet : pour étendre
la fonctionnalité, on n'intervient que dans ce module.
"""


class BaseModule:
    #: identifiant unique (= nom du paquet)
    name = ""
    #: libellé affiché
    label = ""
    #: modules qui doivent être chargés avant celui-ci
    requires = ()
    #: SQL exécuté au démarrage (CREATE TABLE IF NOT EXISTS ...)
    schema = ""
    #: préfixe d'URL du blueprint
    url_prefix = None
    #: entrées de menu : liste de (libellé, endpoint, admin_only)
    nav = ()
    #: ordre dans le menu (plus petit = plus à gauche) ; une entrée de nav peut avoir un 4e élément :
    #: le groupe (menu déroulant), ex. ("Agents", "agents.index", False, "Outils")
    nav_weight = 50

    def blueprint(self):
        """Retourne un flask.Blueprint ou None (module purement « bibliothèque »)."""
        return None

    def init_app(self, app):
        """Hook appelé après l'enregistrement du blueprint et du schéma."""

    def on_startup(self, app):
        """Hook appelé une fois les schémas de tous les modules créés (données initiales)."""

    def dashboard_card(self, user):
        """Carte optionnelle pour le tableau de bord : dict(title, value, link) ou None."""
        return None
