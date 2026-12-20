"""Module SIMULATOR : espace de simulation visuel et interactif.

- un environnement animé du plant (réservoir, chariot-ressort, four, bille sur poutre, jauge)
  et de la chaîne edge capteurs → CVM → actionneurs (+ SVM), qui montre les pannes de CVM ;
- des outils : éditeur de loi, bibliothèque de lois (modèle du plant, expériences, pipelines),
  scénario (échelons de référence, perturbations, pannes, bruit, saturation), comparaison A/B,
  indicateurs (IAE, ISE, dépassement, temps de réponse…), export CSV ;
- des événements injectés « maintenant » pendant la lecture (perturbation, panne, référence).

La simulation est calculée côté serveur avec les mêmes dynamiques Python que le reste de
l'application ; le navigateur ne fait que l'animer.
POINT D'EXTENSION : un nouveau rendu = une fonction dans RENDERERS (template) + `visual`
sur la classe de dynamique ; un nouvel indicateur = une fonction dans metrics.py.
"""
from app.core.module_base import BaseModule


class SimulatorModule(BaseModule):
    name = "simulator"
    label = "Simulateur"
    requires = ("auth", "plants", "control_law", "cost")
    url_prefix = "/simulator"
    nav = (("Scène animée", "simulator.index", False, "Outils"),)
    schema = """
    CREATE TABLE IF NOT EXISTS sim_images (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        owner_id   INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        name       TEXT NOT NULL,
        mime       TEXT NOT NULL,
        data       BLOB NOT NULL,
        size_bytes INTEGER NOT NULL,
        created_at TEXT NOT NULL DEFAULT (datetime('now'))
    );
    """

    def blueprint(self):
        from .routes import bp
        return bp


module = SimulatorModule()
