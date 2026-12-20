"""Outils des agents.

Chaque outil : nom, description (envoyée au LLM), schéma d'arguments, `writes`
(modifie le plan ?) et une fonction (ctx, args) -> résultat JSON.
En mode « conseiller », les outils qui écrivent sont enregistrés comme suggestions
sans être appliqués ; en mode supervisé/autonome ils sont appliqués dans les limites BOUNDS.
"""
import math

from app.core.registry import Registry
from app.modules.algorithms import available_for, resolve as resolve_algorithm
from app.modules.checkpoint import model as ckpt_model
from app.modules.control_law import ParseError, parse
from app.modules.cost import COST_FUNCTIONS
from app.modules.plants import services as plant_services
from app.modules.vms import services as vms

TOOLS = Registry("outil d'agent")


class Tool:
    def __init__(self, name, description, args, writes, phases, fn):
        self.name, self.description, self.args, self.writes, self.phases, self.fn = \
            name, description, args, writes, phases, fn

    def spec(self):
        return {"name": self.name, "description": self.description, "args": self.args}


def tool(name, description, args=None, writes=False, phases=("plan", "review")):
    def deco(fn):
        TOOLS.register(name, Tool(name, description, args or {}, writes, phases, fn))
        return fn
    return deco


class ToolError(ValueError):
    pass


def _known(ctx, name):
    try:
        resolve_algorithm(name, ctx.owner_id)
    except (KeyError, PermissionError, ValueError):
        raise ToolError(f"algorithme inconnu ou non autorisé : {name}")


def _clamp_params(ctx, params):
    b = ctx.bounds
    out = {}
    for k, v in (params or {}).items():
        if not isinstance(v, (int, float, str, bool)):
            continue
        if k in ("iterations", "max_generations") and isinstance(v, (int, float)):
            v = int(min(max(v, 1), b["iterations"]))
        elif k == "pop_size" and isinstance(v, (int, float)):
            v = int(min(max(v, 6), b["pop_size"]))
        out[k] = v
    return out


# ---------------------------------------------------------------- lecture
@tool("analyze_plant", "Analyse le plant en boucle ouverte : stabilité, gain statique estimé, oscillations.")
def analyze_plant(ctx, args):
    return plant_services.analyze(ctx.plant)


@tool("list_algorithms", "Liste les algorithmes disponibles et leurs paramètres principaux.")
def list_algorithms(ctx, args):
    return {name: {"label": cls.label, "family": cls.family,
                   "params": {p.name: p.default for p in cls.params[:6]}}
            for name, cls in available_for(ctx.owner_id).items()}


@tool("list_vms", "Liste les CVM libres (MIPS, pannes passées).", phases=("plan",))
def list_vms(ctx, args):
    return [{"id": c["id"], "name": c["name"], "mips": c["mips"], "failures": c["failures"]}
            for c in vms.list_cvms() if c["status"] == "free"]


@tool("evaluate_law", "Simule une loi écrite (ex. '3*e + 0.5*ie') sur le plant et renvoie son coût θ.",
      {"expression": "string"})
def evaluate_law(ctx, args):
    try:
        tree = parse(str(args.get("expression", "")))
    except ParseError as e:
        raise ToolError(str(e))
    ev = plant_services.make_evaluator(ctx.plant, ctx.plan["cost_fn"], ctx.plan["epsilon"])
    return {"expression": str(tree), "cost": round(ev(tree, 0), 6)}


@tool("get_results", "Classement des algorithmes déjà exécutés (coût θ, loi trouvée).", phases=("review",))
def get_results(ctx, args):
    ranking = sorted(ctx.results, key=lambda r: r["cost"])
    return {"ranking": [{"algorithm": r["algorithm"], "cost": r["cost"], "law": r["law_str"],
                         "iterations": r.get("iterations"), "failures": r["stats"].get("failures")}
                        for r in ranking]}


# ---------------------------------------------------------------- écriture
@tool("choose_vm", "Choisit la CVM : policy = fastest | least_failures | specific (avec cvm_id).",
      {"policy": "fastest|least_failures|specific", "cvm_id": "int (si specific)"}, writes=True, phases=("plan",))
def choose_vm(ctx, args):
    policy = args.get("policy", "fastest")
    if policy not in ("fastest", "least_failures", "specific"):
        raise ToolError("policy inconnue")
    ctx.plan["vm"] = {"policy": policy, "cvm_id": int(args["cvm_id"]) if policy == "specific" else None}
    return ctx.plan["vm"]


@tool("set_objective", "Règle l'objectif : epsilon (pénalisation de l'actionnement) et cost_fn.",
      {"epsilon": "float ≥ 0", "cost_fn": "|".join(COST_FUNCTIONS.names())}, writes=True, phases=("plan",))
def set_objective(ctx, args):
    eps = float(args.get("epsilon", ctx.plan["epsilon"]))
    if not (0 <= eps <= 10) or math.isnan(eps):
        raise ToolError("epsilon ∈ [0, 10]")
    cost_fn = args.get("cost_fn", ctx.plan["cost_fn"])
    from app.modules.cost import get_cost
    try:
        get_cost(cost_fn, ctx.owner_id)
    except (KeyError, PermissionError, ValueError):
        raise ToolError(f"fonction de coût inconnue : {cost_fn}")
    ctx.plan["epsilon"], ctx.plan["cost_fn"] = eps, cost_fn
    return {"epsilon": eps, "cost_fn": cost_fn}


@tool("select_algorithms", "Choisit les algorithmes à exécuter (comparés ensuite) : liste de {name, params}.",
      {"algorithms": "[{name, params}]"}, writes=True, phases=("plan",))
def select_algorithms(ctx, args):
    items = args.get("algorithms") or []
    if not isinstance(items, list) or not items:
        raise ToolError("liste d'algorithmes vide")
    chosen = []
    for it in items[: ctx.bounds["algorithms"]]:
        name = it.get("name") if isinstance(it, dict) else str(it)
        _known(ctx, name)
        chosen.append({"name": name, "params": _clamp_params(ctx, it.get("params") if isinstance(it, dict) else {})})
    ctx.plan["algorithms"] = chosen
    return {"algorithms": chosen}


@tool("configure_checkpoint", "Règle les checkpoints : interval ('optimal' ou secondes), phi_c, eta (taux de panne).",
      {"interval": "'optimal' | float", "phi_c": "float", "eta": "float"}, writes=True, phases=("plan",))
def configure_checkpoint(ctx, args):
    ck = ctx.plan["checkpoint"]
    if "phi_c" in args:
        ck["phi_c"] = max(float(args["phi_c"]), 0.0)
    if "eta" in args:
        ck["eta"] = max(float(args["eta"]), 0.0)
    iv = args.get("interval", "optimal")
    ck["interval"] = 0 if iv == "optimal" else max(float(iv), 0.0)
    young = ckpt_model.optimal_interval(1 / ck["eta"], ck["phi_c"]) if ck["eta"] > 0 else None
    return {**ck, "young_interval_s": round(young, 3) if young else None}


@tool("propose_law", "Propose une loi (expression) comme graine pour les algorithmes ; renvoie son coût.",
      {"expression": "string"}, writes=True, phases=("plan",))
def propose_law(ctx, args):
    res = evaluate_law(ctx, args)
    if len(ctx.plan["seeds"]) < 5:
        ctx.plan["seeds"].append(str(args["expression"]))
    return res


@tool("request_rerun", "Relance un algorithme avec de nouveaux paramètres (dans la limite des relances).",
      {"algorithm": "string", "params": "object"}, writes=True, phases=("review",))
def request_rerun(ctx, args):
    if ctx.reruns_left() <= 0:
        raise ToolError("plus de relance autorisée")
    name = args.get("algorithm")
    _known(ctx, name)
    req = {"name": name, "params": _clamp_params(ctx, args.get("params"))}
    ctx.rerun_requests.append(req)
    ctx.reruns_used += 1
    return {"queued": req, "reruns_left": ctx.reruns_left()}


@tool("finish", "Termine la phase avec un court résumé.", {"summary": "string"})
def finish(ctx, args):
    return {"summary": str(args.get("summary", ""))[:1000]}
