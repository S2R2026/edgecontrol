from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from app.core.security import login_required
from . import services
from .providers import PROVIDERS

bp = Blueprint("llm", __name__, template_folder="templates")


def _owned(config_id):
    row = services.get(config_id)
    if row is None:
        abort(404)
    if row["owner_id"] != g.user["id"]:
        abort(403)
    return row


@bp.route("/")
@login_required
def index():
    return render_template("llm/index.html", configs=services.list_for(g.user["id"]), providers=PROVIDERS.items(),
                           calls=services.recent_calls(g.user["id"]), edit=None)


@bp.route("/new", methods=["POST"])
@login_required
def create():
    try:
        services.save(g.user["id"], request.form)
        flash("Configuration LLM enregistrée.", "success")
    except (ValueError, KeyError) as e:
        flash(str(e), "danger")
    return redirect(url_for("llm.index"))


@bp.route("/<int:config_id>/edit", methods=["GET", "POST"])
@login_required
def edit(config_id):
    row = _owned(config_id)
    if request.method == "POST":
        try:
            services.save(g.user["id"], request.form, config_id=config_id)
            flash("Configuration mise à jour.", "success")
            return redirect(url_for("llm.index"))
        except (ValueError, KeyError) as e:
            flash(str(e), "danger")
    return render_template("llm/index.html", configs=services.list_for(g.user["id"]), providers=PROVIDERS.items(),
                           calls=services.recent_calls(g.user["id"]), edit=row)


@bp.route("/<int:config_id>/delete", methods=["POST"])
@login_required
def delete(config_id):
    _owned(config_id)
    services.delete(config_id)
    flash("Configuration supprimée.", "success")
    return redirect(url_for("llm.index"))


@bp.route("/test", methods=["POST"])
@login_required
def test():
    cid = request.form.get("config_id", type=int)
    if cid:
        _owned(cid)
    client = services.get_client(cid, g.user["id"], purpose="test")
    try:
        reply = client.complete("You are a connectivity check. Answer with the single word: pong.", "ping")
        flash(f"{client.label} a répondu : {reply.strip()[:200]}", "success")
    except Exception as e:  # noqa: BLE001
        flash(f"{client.label} : {e}", "danger")
    return redirect(url_for("llm.index"))
