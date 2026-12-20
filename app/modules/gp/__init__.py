"""Module GP : programmation génétique pour apprendre la loi de commande (section 4.1).

Module « bibliothèque » indépendant de Flask et de la base de données :
- config.py     : paramètres (taille de population, profondeur, critères d'arrêt...)
- selection.py  : méthodes de sélection (roulette pondérée — extensible)
- operators.py  : croisement / mutation sur les arbres
- engine.py     : boucle de l'Algorithme 1, avec snapshot()/restore() pour les checkpoints
- hybrid.py     : variantes proposées (GP + DE, GP + RL, GP + CBL et combinaisons) ; GPEngine reste inchangé
- casebase.py   : base de cas (plants traités, lois, populations) pour l'initialisation CBL
"""
from app.core.module_base import BaseModule

from .config import GPConfig  # noqa: F401
from .engine import GPEngine  # noqa: F401
from .hybrid import VARIANT_LABELS, VARIANTS, HybridConfig, HybridGPEngine, make_engine  # noqa: F401
from .casebase import CaseBase, plant_distance  # noqa: F401


class GPModule(BaseModule):
    name = "gp"
    label = "Programmation génétique"
    requires = ("control_law",)


module = GPModule()
