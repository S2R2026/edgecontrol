import json

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from app.core.security import can_access, login_required
from app.modules.llm import services as llm_services
from app.modules.plants import repository as plants_repo
from . import services
from .context import AgentContext
from .runner import run_agent
from .tools import TOOLS

bp = Blueprint("agents", __name__, template_folder="templates")


def _owned(agent_id):
    a = services.get(agent_id)
    if a is None:
        abort(404)
    if a["owner_id"] != g.user["id"]:
        abort(403)
    return a


def _form_ctx(edit=None):
    return dict(agents=services.list_for(g.user["id"]), llms=llm_services.list_for(g.user["id"]),
                tools=[t for n, t in TOOLS.items() if n != "finish"], presets=services.PRESETS, edit=edit,
                edit_tools=json.loads(edit["tools"]) if edit else services.PRESETS["planner"],
                roles=services.ROLES, autonomies=services.AUTONOMIES, objectives=services.OBJECTIVES)


@bp.route("/")
@login_required
def index():
    return render_template("agents/index.html", **_form_ctx(), plants=plants_repo.list_for(g.user))


@bp.route("/save", methods=["POST"])
@bp.route("/<int:agent_id>/save", methods=["POST"])
@login_required
def save(agent_id=None):
    if agent_id:
        _owned(agent_id)
    try:
        services.save(g.user["id"], request.form, agent_id)
        flash("Agent enregistré.", "success")
    except (ValueError, KeyError) as e:
        flash(str(e), "danger")
    return redirect(url_for("agents.index"))


@bp.route("/<int:agent_id>/edit")
@login_required
def edit(agent_id):
    return render_template("agents/index.html", **_form_ctx(_owned(agent_id)), plants=plants_repo.list_for(g.user))


@bp.route("/<int:agent_id>/delete", methods=["POST"])
@login_required
def delete(agent_id):
    _owned(agent_id)
    services.delete(agent_id)
    flash("Agent supprimé.", "success")
    return redirect(url_for("agents.index"))


@bp.route("/<int:agent_id>/try", methods=["POST"])
@login_required
def try_agent(agent_id):
    """Bac à sable : exécute la phase de planification à blanc et montre la trace."""
    agent = _owned(agent_id)
    plant = plants_repo.get(request.form.get("plant_id", type=int) or 0)
    if plant is None or not can_access(plant["owner_id"]):
        flash("Choisissez un de vos plants.", "danger")
        return redirect(url_for("agents.index"))
    trace = []
    ctx = AgentContext(plant, g.user["id"])
    summary = run_agent(agent, request.form.get("phase", "plan"), ctx, emit=lambda k, p: trace.append((k, p)))
    return render_template("agents/trial.html", agent=agent, plant=plant, trace=trace, summary=summary,
                           plan=ctx.plan, suggestions=ctx.suggestions)
