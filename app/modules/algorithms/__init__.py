"""Module ALGORITHMS : catalogue d'algorithmes d'apprentissage de la loi de commande.

Tous respectent le même contrat (base.Algorithm) : initialize / step / done /
snapshot / restore / best / best_cost / history. Ils sont donc interchangeables
dans l'exécuteur checkpointé, les pipelines et les comparaisons.

POINT D'EXTENSION — ajouter un algorithme = un fichier dans ce dossier :

    @ALGORITHMS.register("mon_algo")
    class MonAlgo(Algorithm):
        label = "..."; params = [Param("iterations", "int", 30, 1, 500)]
        def initialize(self): ...
        def step(self): ...
puis l'importer dans catalog.py. Il apparaît alors dans les formulaires.
"""
from app.core.module_base import BaseModule

from .base import ALGORITHMS, RESOLVERS, Algorithm, Param, available_for, resolve  # noqa: F401
from . import catalog  # noqa: F401  (enregistre les algorithmes)
from .task import AlgorithmTask, build_algorithm  # noqa: F401


class AlgorithmsModule(BaseModule):
    name = "algorithms"
    label = "Algorithmes"
    requires = ("control_law", "gp")
    url_prefix = "/algorithms"
    nav = (("Algorithmes", "algorithms.index", False, "Outils"),)

    def blueprint(self):
        from .routes import bp
        return bp


module = AlgorithmsModule()
