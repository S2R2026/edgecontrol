"""Routes du Studio.

Le Studio n'a pas de table : il compose les services des autres modules
(scénarios, simulateur, algorithmes, algorithmes personnels, LLM, agents, pipelines)
et n'écrit que par leurs fonctions de service.
"""
import json
import math

from flask import Blueprint, current_app, g, jsonify, render_template, request, url_for

from app.core import tasks
from app.core.security import can_access, login_required
from app.modules.agents import services as agent_services
from app.modules.algorithms import available_for
from app.modules.cost import available_costs
from app.modules.llm import services as llm_services
from app.modules.llm.providers import PROVIDERS
from app.modules.pipelines import repository as pipelines_repo
from app.modules.pipelines.runtime import run_pipeline
from app.modules.pipelines.stages import STAGES, StageError, validate_definition
from app.modules.plants import dynamics as dyn
from app.modules.plants import repository as plants_repo
from app.modules.scenarios import metrics as scen_metrics
from app.modules.scenarios.metrics import describe as metric_info
from app.modules.simulator import services as sim
from app.modules.user_algorithms import services as ua
from app.modules.vms import services as vms
from . import dsl, presets

bp = Blueprint("studio", __name__, template_folder="templates", static_folder="static")
PREVIEW_POINTS = 500


def _json():
    return request.get_json(force=True, silent=True) or {}


def _err(message, status=400, **extra):
    return jsonify({"error": str(message), **extra}), status


def _owned_plant(plant_id):
    p = plants_repo.get(int(plant_id or 0))
    if p is None or not can_access(p["owner_id"]):
        return None
    return p


# ---------------------------------------------------------------- données d'amorçage
def _algorithms(owner_id):
    out = {}
    for name, cls in available_for(owner_id).items():
        d = cls.describe()
        d["user"] = name.startswith("user:")
        d["presets"] = presets.presets_for(name, d["params"])
        for p in d["params"]:
            p["essential"] = p["name"] in presets.ESSENTIAL
        out[name] = d
    return out


def _llms(owner_id):
    return [{"id": c["id"], "name": c["name"], "model": c["model"], "provider": c["provider"]}
            for c in llm_services.list_for(owner_id)]


def _agents(owner_id):
    return [{"id": a["id"], "name": a["name"], "autonomy": a["autonomy"], "role": a["role"],
             "llm_config_id": a["llm_config_id"]} for a in agent_services.list_for(owner_id)]


def _dyn_label(name):
    try:
        return dyn.get_class(name).label
    except Exception:  # noqa: BLE001
        return name


def _bootstrap():
    uid = g.user["id"]
    plants = plants_repo.list_for(g.user)
    return {
        "plants": [{"id": p["id"], "name": p["name"], "dynamics": p["dynamics"], "reference": p["reference"],
                    "dt": p["dt"], "duration": round(p["steps"] * p["dt"], 4), "noise": p["noise"],
                    "has_model": bool(p["learning_model"]),
                    "dynamics_label": _dyn_label(p["dynamics"])} for p in plants],
        "algorithms": _algorithms(uid),
        "default_algorithms": presets.DEFAULT_ALGORITHMS,
        "preset_labels": presets.PRESET_LABELS,
        # l'ordre d'affichage est donné par des listes (les objets JSON sont triés par clé)
        "preset_order": list(presets.PRESET_LABELS),
        "template_order": list(presets.PIPELINE_TEMPLATES),
        "stage_order": list(STAGES.names()),
        "stage_types": {n: c.schema(uid) for n, c in STAGES.items()},
        "costs": dict(available_costs(uid)),
        "templates": {k: {"label": t["label"], "description": t["description"], "stages": t["build"]("__AGENT__")}
                      for k, t in presets.PIPELINE_TEMPLATES.items()},
        "agents": _agents(uid),
        "llms": _llms(uid),
        "providers": {n: {"label": c.label, "needs_key": c.needs_key, "models": c.suggested_models, "help": c.help,
                          "base_url": c.default_base_url} for n, c in PROVIDERS.items()},
        "cvms": [{"id": c["id"], "name": c["name"], "mips": c["mips"]} for c in vms.list_cvms()],
        "metrics": metric_info(uid),
        "python_allowed": ua.python_allowed(g.user),
        "laws": sim.law_library(g.user),
    }


@bp.route("/")
@login_required
def index():
    data = _bootstrap()
    return render_template("studio/index.html", boot=data, plant_id=request.args.get("plant_id", type=int),
                           dsl_example=dsl.format({"duration": 20, "reference": 1,
                                                   "disturbances": [{"t": 8, "amplitude": -0.5}],
                                                   "failures": [{"t": 12, "duration": 2}]}))


# ---------------------------------------------------------------- scénario
@bp.route("/api/scenario/parse", methods=["POST"])
@login_required
def scenario_parse():
    definition, errors = dsl.parse(_json().get("text", ""), known_measures=set(metric_info(g.user["id"])))
    return jsonify({"definition": definition, "errors": errors})


@bp.route("/api/scenario/format", methods=["POST"])
@login_required
def scenario_format():
    return jsonify({"text": dsl.format(_json().get("definition") or {})})


def _downsample(run, dt, steps):
    stride = max(1, math.ceil(steps / PREVIEW_POINTS))
    idx = range(0, len(run["alpha"]), stride)
    return {"label": run["label"], "law": run["law"], "theta": run["theta"], "diverged": run["diverged"],
            "metrics": run["metrics"], "dt": dt * stride,
            "y": [run["alpha"][i][0] for i in idx], "s": [run["sigma"][i] for i in idx],
            "ref": [run["ref"][i] for i in idx], "down": [1 if run["cvm_down"][i] else 0 for i in idx]}


@bp.route("/api/preview", methods=["POST"])
@login_required
def preview():
    """Simule le scénario courant avec une ou deux lois (aperçu léger du simulateur)."""
    data = _json()
    if not _owned_plant(data.get("plant_id")):
        return _err("Plant introuvable", 404)
    sc = dict(data.get("scenario") or {})
    sc["failures"] = [f for f in sc.get("failures", []) if float(f.get("duration", 0)) > 0]
    info = metric_info(g.user["id"])
    sc["measures"] = [m for m in (data.get("measures") or []) if m in info][:12]
    try:
        out = sim.run({"plant_id": data["plant_id"], "laws": (data.get("laws") or [{"source": "none"}])[:2],
                       "scenario": sc})
    except sim.SimError as e:
        return _err(e)
    runs = []
    for r in out["runs"]:
        r["metrics"] = scen_metrics.compute(r, sc, out["dt"])     # intégrés + scénario + indicateurs choisis
        runs.append(_downsample(r, out["dt"], out["steps"]))
    return jsonify({"runs": runs, "metric_info": info, "dt": out["dt"], "steps": out["steps"]})


# ---------------------------------------------------------------- algorithmes personnels
@bp.route("/api/algorithms/import", methods=["POST"])
@login_required
def algorithm_import():
    form = request.form.to_dict()
    try:
        aid = ua.save(g.user, form, request.files.get("file"))
    except (ua.AlgoError, ValueError, KeyError, TypeError) as e:
        return _err(e)
    name = f"user:{aid}"
    return jsonify({"name": name, "algorithms": _algorithms(g.user["id"])})


@bp.route("/api/algorithms/test", methods=["POST"])
@login_required
def algorithm_test():
    data = _json()
    plant = _owned_plant(data.get("plant_id"))
    name = str(data.get("name", ""))
    if plant is None or not name.startswith("user:"):
        return _err("Plant ou algorithme invalide")
    row = ua.get(int(name.split(":", 1)[1]))
    if row is None or row["owner_id"] != g.user["id"]:
        return _err("Algorithme introuvable", 404)
    try:
        return jsonify(ua.test_run(g.user["id"], row["id"], plant, iterations=3))
    except Exception as e:  # noqa: BLE001 — l'erreur du service ou de l'API externe est affichée
        return _err(f"{type(e).__name__}: {e}")


# ---------------------------------------------------------------- LLM et agents
@bp.route("/api/llm", methods=["POST"])
@login_required
def llm_add():
    data = _json()
    before = {c["id"] for c in _llms(g.user["id"])}
    try:
        llm_services.save(g.user["id"], data)
    except (ValueError, KeyError) as e:
        return _err(e)
    llms = _llms(g.user["id"])
    new = [c["id"] for c in llms if c["id"] not in before]
    return jsonify({"llms": llms, "id": new[0] if new else None})


@bp.route("/api/llm/test", methods=["POST"])
@login_required
def llm_test():
    cid = _json().get("config_id") or None
    try:
        client = llm_services.get_client(int(cid) if cid else None, g.user["id"], purpose="test")
        reply = client.complete("You are a connectivity check. Answer with the single word: pong.", "ping")
        return jsonify({"ok": True, "label": client.label, "reply": reply.strip()[:200]})
    except Exception as e:  # noqa: BLE001
        return jsonify({"ok": False, "error": str(e)[:300]})


@bp.route("/api/agents", methods=["POST"])
@login_required
def agent_add():
    data = _json()
    form = dict(presets.AGENT_PRESETS["planner"])
    for k in ("name", "autonomy", "objective", "instructions"):
        if data.get(k):
            form[k] = data[k]
    form["llm_config_id"] = data.get("llm_config_id") or None
    try:
        aid = agent_services.save(g.user["id"], form)
    except (ValueError, KeyError) as e:
        return _err(e)
    return jsonify({"id": aid, "agents": _agents(g.user["id"])})


@bp.route("/api/agents/<int:agent_id>/llm", methods=["POST"])
@login_required
def agent_set_llm(agent_id):
    """Change le LLM d'un agent existant (les autres réglages sont conservés)."""
    row = agent_services.get(agent_id)
    if row is None or row["owner_id"] != g.user["id"]:
        return _err("Agent introuvable", 404)
    form = {k: row[k] for k in ("name", "role", "instructions", "autonomy", "objective", "max_steps", "max_rounds")}
    form["tools"] = json.loads(row["tools"])
    form["llm_config_id"] = _json().get("llm_config_id") or None
    try:
        agent_services.save(g.user["id"], form, agent_id)
    except (ValueError, KeyError) as e:
        return _err(e)
    return jsonify({"agents": _agents(g.user["id"])})


# ---------------------------------------------------------------- pipeline
@bp.route("/api/pipeline/validate", methods=["POST"])
@login_required
def pipeline_validate():
    try:
        validate_definition(_json().get("definition") or {}, g.user["id"])
    except (StageError, ValueError, KeyError, TypeError) as e:
        return jsonify({"ok": False, "error": str(e)})
    return jsonify({"ok": True})


@bp.route("/api/pipeline/run", methods=["POST"])
@login_required
def pipeline_run():
    data = _json()
    plant = _owned_plant(data.get("plant_id"))
    if plant is None:
        return _err("Choisissez un de vos plants")
    try:
        definition = validate_definition(data.get("definition") or {}, g.user["id"])
    except (StageError, ValueError, KeyError, TypeError) as e:
        return _err(e)
    existing = pipelines_repo.get(int(data["pipeline_id"])) if data.get("pipeline_id") else None
    reuse = existing["id"] if existing is not None and existing["owner_id"] == g.user["id"] else None
    pid = pipelines_repo.save(g.user["id"], plant["id"], (data.get("name") or "Pipeline du Studio").strip()[:100],
                              definition, reuse)
    rid = pipelines_repo.create_run(pipelines_repo.get(pid))
    tasks.submit(current_app._get_current_object(), run_pipeline, rid)
    return jsonify({"pipeline_id": pid, "run_id": rid,
                    "run_url": url_for("pipelines.run_view", run_id=rid),
                    "data_url": url_for("pipelines.run_data", run_id=rid)})
