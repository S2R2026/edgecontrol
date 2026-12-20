"""Module COST : fonctions de coût θ(α, σ) = θα + ε·θσ (équation 3).

Module « bibliothèque ». Pour ajouter un critère (ITAE, dépassement, ...),
éditer uniquement functions.py.
"""
from app.core.module_base import BaseModule

from .functions import COST_FUNCTIONS, COST_RESOLVERS, available_costs, evaluate_cost, get_cost  # noqa: F401


class CostModule(BaseModule):
    name = "cost"
    label = "Fonctions de coût"


module = CostModule()
