"""Configuration globale de l'application.

Pour ajouter / retirer une fonctionnalité, il suffit d'éditer ENABLED_MODULES :
chaque entrée est un paquet Python situé dans app/modules/ qui expose un objet
`module` (instance de app.core.module_base.BaseModule).
"""
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get("EDGE_SECRET_KEY", "change-me-in-production")
    DATABASE = os.environ.get("EDGE_DATABASE", os.path.join(BASE_DIR, "instance", "edge.db"))

    # Ordre = ordre de chargement. Les dépendances déclarées (`requires`) sont vérifiées.
    ENABLED_MODULES = [
        "auth",          # utilisateurs, rôles, session
        "vms",           # CVM / SVM, stockage d'états, cryptographie
        "control_law",   # arbres de lois de commande  σ = C(α)
        "cost",          # fonctions de coût  θ = θα + ε·θσ
        "plants",        # enregistrement des plants, dynamiques dα/dt = f(α,σ)
        "gp",            # moteur de programmation génétique (Algorithme 1)
        "checkpoint",    # modèle et simulateur de checkpoints (Algorithme 3, éq. 9-11)
        "experiments",   # orchestration : GP + checkpoints sur une CVM
        "algorithms",    # catalogue : GP, PID (DE, PSO), recherche aléatoire, recherche guidée par LLM
        "user_algorithms",  # algorithmes personnalisés : modèle paramétrique, API externe, script Python
        "llm",           # choix du LLM : Claude, compatible OpenAI, Ollama, simulateur local
        "agents",        # agents LLM : rôle, objectif, autonomie, outils
        "simulator",     # espace de simulation visuel et interactif
        "scenarios",     # scénarios expérimentaux et campagnes de comparaison
        "formulas",      # formules existantes et personnelles : lois, coûts, dynamiques, indicateurs, actionneurs
        "pipelines",     # orchestration LLM → Agent → Algorithme → VM → Checkpoint → Plant
        "studio",        # espace de travail du simulateur : scénario → algorithmes → pipeline & LLM → lancement
    ]

    # Algorithmes personnalisés
    #  - API externes : les adresses locales/privées sont refusées (protection SSRF) sauf si autorisées
    ALLOW_PRIVATE_ALGO_URLS = os.environ.get("EDGE_ALLOW_PRIVATE_ALGO_URLS") == "1"
    #  - scripts Python téléversés : exécutés sur le serveur, donc désactivés par défaut et réservés aux admins
    ALLOW_PYTHON_ALGORITHMS = os.environ.get("EDGE_ALLOW_PYTHON_ALGOS") == "1"

    # Nombre d'expériences GP exécutées en parallèle (multi-utilisateur)
    WORKER_THREADS = int(os.environ.get("EDGE_WORKERS", "4"))

    # Infrastructure edge créée au premier démarrage
    # Serveurs edge créés au premier démarrage ; les CVM et SVM par défaut y sont réparties.
    # latency_ms = latence réseau plant ↔ edge (aller simple), ajoutée à la boucle de commande.
    DEFAULT_EDGES = [
        {"name": "Edge-1", "location": "Atelier A", "latency_ms": 0},
        {"name": "Edge-2", "location": "Atelier B", "latency_ms": 0},
    ]
    DEFAULT_CVMS = [
        {"name": "CVM-1", "mips": 2000, "ram_mb": 2048},
        {"name": "CVM-2", "mips": 3000, "ram_mb": 4096},
        {"name": "CVM-3", "mips": 1500, "ram_mb": 1024},
        {"name": "CVM-4", "mips": 4000, "ram_mb": 8192},
    ]
    DEFAULT_SVMS = [
        {"name": "SVM-1", "capacity_mb": 10240},
    ]


class TestConfig(Config):
    TESTING = True
    ALLOW_PRIVATE_ALGO_URLS = True
    ALLOW_PYTHON_ALGORITHMS = True
    SECRET_KEY = "test"
    WORKER_THREADS = 1
