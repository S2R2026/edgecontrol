"""Module STUDIO : l'espace de travail du simulateur, en quatre étapes.

    1. Scénario      éditeur visuel (frise d'événements glissables) et texte (langage dsl.py),
                     modèles prédéfinis, aperçu simulé immédiat ;
    2. Algorithmes   catalogue (GP en tête), préréglages Rapide / Équilibré / Approfondi,
                     hyperparamètres essentiels (mode guidé) ou complets (mode expert),
                     import d'algorithmes personnels (script, API, modèle, fichier) ;
    3. Pipeline      constructeur par glisser-déposer : étapes Plant, Agent, CVM, Checkpoints,
                     Algorithmes, Déploiement, avec les LLM reliés aux agents et à la recherche guidée ;
    4. Lancer        vérification, exécution suivie en direct, rejeu de la loi trouvée sur le scénario.

Le Studio ne possède aucune table : il compose les services des autres modules.
POINT D'EXTENSION : préréglages et gabarits dans presets.py ; syntaxe du scénario dans dsl.py.
"""
from app.core.module_base import BaseModule


class StudioModule(BaseModule):
    name = "studio"
    label = "Studio"
    requires = ("auth", "plants", "simulator", "scenarios", "algorithms", "user_algorithms", "llm", "agents",
                "pipelines")
    url_prefix = "/studio"
    nav = (("Simulateur", "studio.index", False),)
    nav_weight = 1

    def blueprint(self):
        from .routes import bp
        return bp


module = StudioModule()
