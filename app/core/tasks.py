"""Exécution des tâches longues (expériences GP) dans un pool de threads partagé.

Plusieurs utilisateurs peuvent lancer des expériences simultanément ; chaque
tâche reçoit son propre contexte d'application et sa propre connexion SQLite.
"""
from concurrent.futures import ThreadPoolExecutor
import logging
import traceback

log = logging.getLogger("edge.tasks")


def init_app(app):
    app.extensions["edge_executor"] = ThreadPoolExecutor(
        max_workers=app.config.get("WORKER_THREADS", 4), thread_name_prefix="edge-worker"
    )


def submit(app, fn, *args, **kwargs):
    def runner():
        with app.app_context():
            try:
                return fn(*args, **kwargs)
            except Exception:  # journalisé ; le module gère son propre statut d'erreur
                log.error("Tâche en échec :\n%s", traceback.format_exc())
                raise
    return app.extensions["edge_executor"].submit(runner)
