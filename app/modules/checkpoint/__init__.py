"""Module CHECKPOINT : tolérance aux pannes des CVM (section 4.2).

- model.py     : formules analytiques (intervalle éq. 9, temps attendu éq. 10,
                 intervalle optimal éq. 11, règle « checkpointer seulement si utile ») ;
- executor.py  : Algorithme 3 — exécute une tâche par unités de travail en
                 simulant les pannes (taux η), sauvegarde périodique, rollback /
                 restart. Toute tâche exposant step/done/snapshot/restore peut être
                 protégée (le moteur GP l'est par le module experiments) ;
- routes.py    : calculateur interactif (analytique vs Monte-Carlo).
"""
from app.core.module_base import BaseModule

from .executor import CheckpointedExecutor, CheckpointParams  # noqa: F401


class CheckpointModule(BaseModule):
    name = "checkpoint"
    label = "Checkpoints"
    requires = ("auth",)
    url_prefix = "/checkpoint"
    nav = (("Checkpoints", "checkpoint.calculator", False, "Outils"),)

    def blueprint(self):
        from .routes import bp
        return bp


module = CheckpointModule()
