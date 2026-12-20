"""Module CONTROL_LAW : représentation arborescente des lois de commande σ = C(α).

Module « bibliothèque » (pas de routes). Pour ajouter une primitive
(ex. tanh, max, seuil), éditer uniquement primitives.py.
"""
from app.core.module_base import BaseModule

from .primitives import PRIMITIVES  # noqa: F401
from .tree import Node, random_tree, terminals_for  # noqa: F401
from .parser import ParseError, parse, pid_tree, to_expression  # noqa: F401


class ControlLawModule(BaseModule):
    name = "control_law"
    label = "Lois de commande"


module = ControlLawModule()
