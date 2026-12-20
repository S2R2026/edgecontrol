"""Types d'étapes de pipeline.

Chaque type déclare :
  - label / description / fields : ce que le constructeur visuel affiche et valide ;
  - seed(plan, cfg)  : contribution au plan initial (avant toute exécution) ;
  - run(rt, cfg)     : exécution ; renvoie un court résumé affiché sur le nœud du pipeline.
`rt` est le PipelineRuntime (runtime.py) : il donne accès au contexte partagé (rt.ctx),
au journal (rt.emit), à la CVM et à l'exécution d'un algorithme (rt.run_algorithm).
"""
from app.core.registry import Registry
from app.modules.agents import services as agent_services
from app.modules.agents.runner import run_agent
from app.modules.algorithms import resolve as resolve_algorithm
from app.modules.checkpoint import model as ckpt_model
from app.modules.cost import COST_FUNCTIONS, get_cost
from app.modules.plants import services as plant_services

STAGES = Registry("type d'étape")


class StageError(ValueError):
    pass


def field(name, label, kind, default=None, **kw):
    return {"name": name, "label": label, "kind": kind, "default": default, **kw}


class Stage:
    label = ""
    description = ""
    fields = []
    max_count = 99

    @classmethod
    def schema(cls, owner_id=None):
        """Description du formulaire. Avec owner_id, les choix de fonction de coût incluent ses formules."""
        import copy
        fields = copy.deepcopy(cls.fields)
        if owner_id is not None:
            from app.modules.cost import available_costs
            for f in fields:
                if f["name"] == "cost_fn":
                    f["choices"] = [n for n, _ in available_costs(owner_id)]
        return {"label": cls.label, "description": cls.description, "fields": fields, "max": cls.max_count}

    @classmethod
    def clean(cls, cfg, owner_id):
        """Valide et normalise la configuration saisie dans le constructeur."""
        out = {}
        for f in cls.fields:
            v = cfg.get(f["name"], f["default"])
            if f["kind"] == "number":
                v = float(v if v not in (None, "") else f["default"])
                if "min" in f:
                    v = max(v, f["min"])
                if "max" in f:
                    v = min(v, f["max"])
            elif f["kind"] == "bool":
                v = bool(v) and v not in ("false", "0", "off")
            elif f["kind"] == "choice" and v not in f["choices"]:
                raise StageError(f"{cls.label} : valeur invalide pour {f['label']}")
            elif f["kind"] in ("agent", "cvm", "llm"):
                v = int(v) if v not in (None, "", "null") else None
            out[f["name"]] = v
        return out

    @classmethod
    def seed(cls, plan, cfg):
        pass

    @classmethod
    def run(cls, rt, cfg):
        return ""


# ============================================================================ plant
@STAGES.register("plant")
class PlantStage(Stage):
    label = "Plant"
    description = "Analyse le comportement du plant (boucle ouverte, gain statique, oscillations)."
    fields = []
    max_count = 1

    @classmethod
    def run(cls, rt, cfg):
        a = plant_services.analyze(rt.ctx.plant)
        rt.analysis = a
        rt.emit("log", {"message": "Analyse du plant", "analysis": a})
        state = "instable" if a["open_loop_unstable"] else ("oscillant" if a["oscillatory"] else "stable")
        return f"{a['dynamics']} — {state}"


# ============================================================================ agent
@STAGES.register("agent")
class AgentStage(Stage):
    label = "Agent LLM"
    description = ("Un agent planifie (avant exécution : algorithmes, CVM, ε, checkpoints, lois de départ) "
                   "ou révise (après : classement, relances). Son LLM et son comportement se règlent sur la page Agents.")
    fields = [
        field("agent_id", "Agent", "agent"),
        field("phase", "Phase", "choice", "plan", choices=["plan", "review"]),
    ]

    @classmethod
    def clean(cls, cfg, owner_id):
        out = super().clean(cfg, owner_id)
        a = agent_services.get(out["agent_id"]) if out["agent_id"] else None
        if a is None or a["owner_id"] != owner_id:
            raise StageError("Étape Agent : choisissez un de vos agents (page Agents)")
        return out

    @classmethod
    def run(cls, rt, cfg):
        agent = agent_services.get(cfg["agent_id"])
        if agent is None:
            raise StageError("Agent supprimé")
        if cfg["phase"] == "review" and not rt.ctx.results:
            raise StageError("La révision demande une étape Algorithmes avant elle")
        summary = run_agent(agent, cfg["phase"], rt.ctx, emit=lambda k, p: rt.emit(k, p))
        rt.save_plan()
        if cfg["phase"] == "review":
            while rt.ctx.rerun_requests:
                req = rt.ctx.rerun_requests.pop(0)
                rt.emit("log", {"message": f"Relance demandée par l'agent : {req['name']}", "params": req["params"]})
                rt.ensure_cvm()
                rt.run_algorithm(req["name"], req["params"], tag="relance agent")
        return summary


# ============================================================================ vm
@STAGES.register("vm")
class VMStage(Stage):
    label = "CVM"
    description = "Réserve une Control VM pour le plant (une CVM ne sert qu'un plant à la fois). φ = lg / MIPS."
    fields = [
        field("policy", "Politique", "choice", "fastest",
              choices=["fastest", "plant_edge", "least_failures", "specific"]),
        field("cvm_id", "CVM (si specific)", "cvm"),
    ]
    max_count = 1

    @classmethod
    def seed(cls, plan, cfg):
        plan["vm"] = {"policy": cfg["policy"], "cvm_id": cfg["cvm_id"]}

    @classmethod
    def run(cls, rt, cfg):
        cvm = rt.ensure_cvm()
        return f"{cvm['name']} — {cvm['mips']:.0f} MIPS ({rt.ctx.plan['vm']['policy']})"


# ============================================================================ checkpoint
@STAGES.register("checkpoint")
class CheckpointStage(Stage):
    label = "Checkpoints"
    description = "Tolérance aux pannes de la CVM : sauvegardes en SVM, rollback (p) ou restart (1 − p)."
    fields = [
        field("enabled", "Activer", "bool", True),
        field("eta", "Taux de panne η (1/s)", "number", 0.02, min=0, max=10),
        field("phi_c", "Coût d'une sauvegarde φc (s)", "number", 0.5, min=0, max=100),
        field("interval", "Intervalle I (0 = optimal)", "number", 0, min=0, max=1e6),
        field("p_rollback", "p (rollback réussi)", "number", 0.9, min=0, max=1),
        field("rollback_cost", "ε rollback (s)", "number", 0.5, min=0, max=1000),
        field("restart_cost", "δ restart (s)", "number", 2.0, min=0, max=1000),
        field("failure_seed", "Graine des pannes (indépendante de GP)", "number", 7, min=0, max=2147483647),
    ]
    max_count = 1

    @classmethod
    def seed(cls, plan, cfg):
        plan["checkpoint"] = dict(cfg)

    @classmethod
    def run(cls, rt, cfg):
        ck = rt.ctx.plan["checkpoint"]
        if not ck["enabled"]:
            return "désactivés"
        young = ckpt_model.optimal_interval(1 / ck["eta"], ck["phi_c"]) if ck["eta"] > 0 else float("inf")
        iv = ck["interval"] or young
        rt.emit("log", {"message": "Checkpoints configurés", "checkpoint": ck, "young_interval": young if young != float("inf") else None})
        return f"I = {iv:.2f} s, η = {ck['eta']}, p = {ck['p_rollback']}" if iv != float("inf") else "aucune panne attendue"


# ============================================================================ algorithms
@STAGES.register("algorithms")
class AlgorithmsStage(Stage):
    label = "Algorithmes"
    description = ("Exécute un ou plusieurs algorithmes sur la CVM (chacun protégé par les checkpoints), "
                   "puis les classe par coût θ.")
    fields = [
        field("algorithms", "Algorithmes", "algorithms", [{"name": "gp", "params": {}}]),
        field("cost_fn", "Fonction de coût", "choice", "quadratic", choices=COST_FUNCTIONS.names()),
        field("epsilon", "ε (éq. 3)", "number", 0.01, min=0, max=10),
        field("task_length", "lg (M instructions)", "number", 60000, min=1, max=1e9),
        field("use_plant_model", "Partir du modèle du plant", "bool", True),
        field("llm_config_id", "LLM (recherche guidée)", "llm"),
    ]

    @classmethod
    def clean(cls, cfg, owner_id):
        cost = cfg.get("cost_fn") or "quadratic"
        try:
            get_cost(cost, owner_id)
        except (KeyError, PermissionError, ValueError):
            raise StageError(f"Fonction de coût inconnue ou non autorisée : {cost}")
        out = super().clean({k: v for k, v in cfg.items() if k not in ("algorithms", "cost_fn")}, owner_id)
        out["cost_fn"] = cost
        algos = []
        for a in (cfg.get("algorithms") or [])[:8]:
            name = a.get("name")
            try:
                cls = resolve_algorithm(name, owner_id)
            except (KeyError, PermissionError, ValueError):
                raise StageError(f"Algorithme inconnu ou non autorisé : {name}")
            algos.append({"name": name, "params": cls.coerce_params(a.get("params") or {})})
        if not algos:
            raise StageError("Étape Algorithmes : au moins un algorithme")
        out["algorithms"] = algos
        return out

    @classmethod
    def seed(cls, plan, cfg):
        plan.update(algorithms=cfg["algorithms"], cost_fn=cfg["cost_fn"], epsilon=cfg["epsilon"],
                    task_length=cfg["task_length"])

    @classmethod
    def run(cls, rt, cfg):
        rt.ensure_cvm()
        rt.use_plant_model = cfg["use_plant_model"]
        rt.llm_config_id = cfg["llm_config_id"]
        for a in rt.ctx.plan["algorithms"]:
            rt.run_algorithm(a["name"], a.get("params") or {})
        best = min(rt.ctx.results, key=lambda r: r["cost"])
        return f"{len(rt.ctx.plan['algorithms'])} algorithme(s) — meilleur : {best['label']} θ = {best['cost']:.4g}"


# ============================================================================ deploy
@STAGES.register("deploy")
class DeployStage(Stage):
    label = "Déploiement"
    description = "Choisit la meilleure loi, la signe avec la clé du plant et l'associe au plant."
    fields = [
        field("promote", "Associer au plant", "choice", "if_better", choices=["if_better", "always", "never"]),
        field("sign", "Signer la commande", "bool", True),
    ]
    max_count = 1

    @classmethod
    def run(cls, rt, cfg):
        return rt.deploy(cfg)


ORDER_RULES = [
    ("vm", "algorithms", "L'étape CVM doit précéder les algorithmes"),
    ("algorithms", "deploy", "Le déploiement doit suivre une étape Algorithmes"),
]


def validate_definition(defn, owner_id):
    """Nettoie une définition {stages:[{type, config}]} et vérifie l'ordre des étapes."""
    stages = defn.get("stages") or []
    if not stages:
        raise StageError("Le pipeline est vide")
    if len(stages) > 20:
        raise StageError("20 étapes au maximum")
    cleaned, counts = [], {}
    for s in stages:
        t = s.get("type")
        if t not in STAGES:
            raise StageError(f"Type d'étape inconnu : {t}")
        counts[t] = counts.get(t, 0) + 1
        if counts[t] > STAGES.get(t).max_count:
            raise StageError(f"Une seule étape « {STAGES.get(t).label} » est autorisée")
        cleaned.append({"type": t, "config": STAGES.get(t).clean(s.get("config") or {}, owner_id)})
    types = [s["type"] for s in cleaned]
    if "algorithms" not in types:
        raise StageError("Le pipeline doit contenir une étape Algorithmes")
    for before, after, msg in ORDER_RULES:
        if before in types and after in types and types.index(before) > types.index(after):
            raise StageError(msg)
    for i, s in enumerate(cleaned):
        if s["type"] == "agent" and s["config"]["phase"] == "review" and "algorithms" not in types[:i]:
            raise StageError("Un agent en phase « review » doit suivre une étape Algorithmes")
    return {"stages": cleaned}


def default_definition(agent_id=None):
    stages = [{"type": "plant", "config": {}}]
    if agent_id:
        stages.append({"type": "agent", "config": {"agent_id": agent_id, "phase": "plan"}})
    stages += [
        {"type": "vm", "config": {"policy": "fastest", "cvm_id": None}},
        {"type": "checkpoint", "config": {f["name"]: f["default"] for f in CheckpointStage.fields}},
        {"type": "algorithms", "config": {"algorithms": [{"name": "gp", "params": {}}, {"name": "pid_de", "params": {}}],
                                          "cost_fn": "quadratic", "epsilon": 0.01, "task_length": 60000,
                                          "use_plant_model": True, "llm_config_id": None}},
    ]
    if agent_id:
        stages.append({"type": "agent", "config": {"agent_id": agent_id, "phase": "review"}})
    stages.append({"type": "deploy", "config": {"promote": "if_better", "sign": True}})
    return {"stages": stages}
