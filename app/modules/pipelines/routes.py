import json

from flask import Blueprint, abort, current_app, flash, g, jsonify, redirect, render_template, request, url_for

from app.core import tasks
from app.core.json_utils import json_safe
from app.core.security import can_access, login_required
from app.modules.agents import services as agent_services
from app.modules.algorithms import available_for
from app.modules.llm import services as llm_services
from app.modules.plants import repository as plants_repo
from app.modules.vms import services as vms
from . import repository as repo
from .runtime import run_pipeline
from .stages import STAGES, StageError, default_definition, validate_definition

bp = Blueprint("pipelines", __name__, template_folder="templates")


def _owned_pipeline(pid):
    p = repo.get(pid)
    if p is None:
        abort(404)
    if not can_access(p["owner_id"]):
        abort(403)
    return p


def _owned_run(rid):
    r = repo.get_run(rid)
    if r is None:
        abort(404)
    if not can_access(r["owner_id"]):
        abort(403)
    return r


def _agent_names(owner_id):
    return [{"id": a["id"], "name": a["name"]} for a in agent_services.list_for(owner_id)]


def _builder_ctx(pipeline=None, definition=None, plant_id=None, name=""):
    return dict(
        pipeline=pipeline, name=name or (pipeline["name"] if pipeline else "Mon pipeline"),
        plants=plants_repo.list_for(g.user), plant_id=plant_id or (pipeline["plant_id"] if pipeline else None),
        stage_types={n: c.schema(g.user["id"]) for n, c in STAGES.items()},
        algorithms={n: c.describe() for n, c in available_for(g.user["id"]).items()},
        agents=[{"id": a["id"], "name": a["name"], "autonomy": a["autonomy"]} for a in agent_services.list_for(g.user["id"])],
        cvms=[{"id": c["id"], "name": c["name"], "mips": c["mips"]} for c in vms.list_cvms()],
        llms=[{"id": c["id"], "name": c["name"], "model": c["model"]} for c in llm_services.list_for(g.user["id"])],
        definition=definition,
    )


@bp.route("/")
@login_required
def index():
    return render_template("pipelines/index.html", pipelines=repo.list_for(g.user), runs=repo.recent_runs(g.user),
                           plants=plants_repo.list_for(g.user))


@bp.route("/new", methods=["GET", "POST"])
@bp.route("/<int:pipeline_id>/edit", methods=["GET", "POST"])
@login_required
def builder(pipeline_id=None):
    pipeline = _owned_pipeline(pipeline_id) if pipeline_id else None
    if request.method == "POST":
        raw, name = request.form.get("definition", "{}"), (request.form.get("name") or "Pipeline").strip()[:100]
        plant = plants_repo.get(request.form.get("plant_id", type=int) or 0)
        try:
            if plant is None or not can_access(plant["owner_id"]):
                raise StageError("Choisissez un de vos plants")
            definition = validate_definition(json.loads(raw), g.user["id"])
            pid = repo.save(g.user["id"], plant["id"], name, definition, pipeline_id)
            flash("Pipeline enregistré.", "success")
            if request.form.get("then_run"):
                return redirect(url_for("pipelines.launch", pipeline_id=pid), code=307)
            return redirect(url_for("pipelines.detail", pipeline_id=pid))
        except (StageError, ValueError, KeyError, TypeError) as e:
            flash(str(e), "danger")
            try:
                draft = json.loads(raw)
            except ValueError:
                draft = None
            return render_template("pipelines/builder.html",
                                   **_builder_ctx(pipeline, draft, plant["id"] if plant else None, name))
    if pipeline:
        definition = json.loads(pipeline["definition"])
    else:
        agents = agent_services.list_for(g.user["id"])
        definition = default_definition(agents[0]["id"] if agents else None)
    return render_template("pipelines/builder.html",
                           **_builder_ctx(pipeline, definition, request.args.get("plant_id", type=int)))


@bp.route("/<int:pipeline_id>")
@login_required
def detail(pipeline_id):
    p = _owned_pipeline(pipeline_id)
    return render_template("pipelines/detail.html", pipeline=p, definition=json.loads(p["definition"]),
                           plant=plants_repo.get(p["plant_id"]), runs=repo.runs_for_pipeline(pipeline_id),
                           stage_types={n: c.schema() for n, c in STAGES.items()}, agents=_agent_names(p["owner_id"]))


@bp.route("/<int:pipeline_id>/delete", methods=["POST"])
@login_required
def delete(pipeline_id):
    _owned_pipeline(pipeline_id)
    if any(r["status"] in ("queued", "running", "cancelling") for r in repo.runs_for_pipeline(pipeline_id)):
        flash("Une exécution est en cours.", "warning")
        return redirect(url_for("pipelines.detail", pipeline_id=pipeline_id))
    repo.delete(pipeline_id)
    flash("Pipeline supprimé.", "success")
    return redirect(url_for("pipelines.index"))


@bp.route("/<int:pipeline_id>/run", methods=["POST"])
@login_required
def launch(pipeline_id):
    p = _owned_pipeline(pipeline_id)
    rid = repo.create_run(p)
    tasks.submit(current_app._get_current_object(), run_pipeline, rid)
    return redirect(url_for("pipelines.run_view", run_id=rid))


@bp.route("/runs/<int:run_id>")
@login_required
def run_view(run_id):
    r = _owned_run(run_id)
    return render_template("pipelines/run.html", run=r, definition=json.loads(r["definition"]),
                           stage_types={n: c.schema() for n, c in STAGES.items()}, agents=_agent_names(r["owner_id"]))


@bp.route("/runs/<int:run_id>/data")
@login_required
def run_data(run_id):
    r = _owned_run(run_id)
    since = request.args.get("since", 0, type=int)
    events = [{"id": e["id"], "stage": e["stage_index"], "kind": e["kind"], "t": e["created_at"], "created_at": e["created_at"],
               **json.loads(e["payload"])} for e in repo.events_since(run_id, since)]
    plant = plants_repo.get(r["plant_id"])
    return jsonify(json_safe({
        "status": r["status"], "error": r["error"], "cvm": r["cvm_name"],
        "stages": json.loads(r["stages_state"]),
        "plan": json.loads(r["plan"]) if r["plan"] else None,
        "results": json.loads(r["results"]) if r["results"] else [],
        "best": json.loads(r["best"]) if r["best"] else None,
        "signature": r["signature"], "events": events,
        "reference": plant["reference"], "dt": plant["dt"],
    }))


@bp.route("/runs/<int:run_id>/cancel", methods=["POST"])
@login_required
def cancel(run_id):
    r = _owned_run(run_id)
    if r["status"] in ("queued", "running"):
        repo.update_run(run_id, status="cancelling")
        flash("Annulation demandée.", "info")
    return redirect(url_for("pipelines.run_view", run_id=run_id))
