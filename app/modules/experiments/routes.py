import json

from flask import Blueprint, abort, current_app, flash, g, jsonify, redirect, render_template, request, url_for

from app.core import tasks
from app.core.security import can_access, login_required
from app.modules.checkpoint import CheckpointParams
from app.modules.cost import available_costs, get_cost
from app.modules.gp import GPConfig
from app.modules.gp.selection import SELECTIONS
from app.modules.gp.hybrid import VARIANT_LABELS, VARIANTS
from app.modules.plants import repository as plants_repo
from app.modules.vms import services as vms
from . import repository as repo
from .runner import run_experiment

bp = Blueprint("experiments", __name__, template_folder="templates")

CKPT_FIELDS = ("interval", "phi_c", "eta", "p_rollback", "rollback_cost", "restart_cost", "seed")


def _get_owned(exp_id):
    exp = repo.get(exp_id)
    if exp is None:
        abort(404)
    if not can_access(exp["owner_id"]):
        abort(403)
    return exp


@bp.route("/")
@login_required
def index():
    return render_template("experiments/index.html", experiments=repo.list_for(g.user))


@bp.route("/new", methods=["GET", "POST"])
@login_required
def new():
    plants = plants_repo.list_for(g.user)
    if request.method == "POST":
        try:
            plant = plants_repo.get(int(request.form["plant_id"]))
            if plant is None or not can_access(plant["owner_id"]):
                abort(403)
            gp = GPConfig.from_dict({k: request.form.get(k) for k in GPConfig.__dataclass_fields__})
            ck = {k: float(request.form.get(k) or getattr(CheckpointParams, k)) for k in CKPT_FIELDS}
            ck["seed"] = int(ck["seed"])
            ck["enabled"] = request.form.get("ckpt_enabled") == "on"
            if not 0 <= ck["p_rollback"] <= 1 or ck["eta"] < 0 or ck["phi_c"] < 0:
                raise ValueError("Paramètres de checkpoint hors domaine.")
            cost_fn = request.form.get("cost_fn", "quadratic")
            try:
                get_cost(cost_fn, g.user["id"])
            except (KeyError, PermissionError):
                raise ValueError("Fonction de coût inconnue ou non autorisée")
            epsilon = float(request.form.get("epsilon") or 0.01)
            task_length = float(request.form.get("task_length") or 60000)
            if task_length <= 0:
                raise ValueError("lg doit être > 0")

            variant = request.form.get("variant", "standard")
            if variant not in VARIANTS:
                raise ValueError("Variante de GP inconnue")
            exp_id = repo.create(g.user["id"], plant["id"], None, cost_fn, epsilon, task_length,
                                 {**gp.to_dict(), "variant": variant}, ck)
            preferred = int(request.form["cvm_id"]) if request.form.get("cvm_id") else None
            cvm = vms.allocate_cvm(plant["id"], preferred_id=preferred, edge_id=plant["edge_id"])
            if cvm is None:
                repo.delete(exp_id)
                raise ValueError("Aucune CVM libre : réessayez quand une expérience se termine.")
            repo.update(exp_id, cvm_id=cvm["id"])
            tasks.submit(current_app._get_current_object(), run_experiment, exp_id)
            flash(f"Expérience #{exp_id} lancée sur {cvm['name']}.", "success")
            return redirect(url_for("experiments.detail", exp_id=exp_id))
        except (ValueError, KeyError) as e:
            flash(str(e), "danger")
    return render_template(
        "experiments/new.html", plants=plants, cvms=[c for c in vms.list_cvms() if c["status"] == "free"],
        gp=GPConfig(), ck=CheckpointParams(), cost_fns=available_costs(g.user["id"]), selections=SELECTIONS.names(),
        variants=VARIANT_LABELS,
        selected_plant=request.args.get("plant_id", type=int),
    )


@bp.route("/<int:exp_id>")
@login_required
def detail(exp_id):
    exp = _get_owned(exp_id)
    return render_template("experiments/detail.html", exp=exp, gp=json.loads(exp["gp_params"]),
                           ck=json.loads(exp["ckpt_params"]))


@bp.route("/<int:exp_id>/data")
@login_required
def data(exp_id):
    exp = _get_owned(exp_id)
    plant = plants_repo.get(exp["plant_id"])
    return jsonify({
        "status": exp["status"], "best_cost": exp["best_cost"], "best_law": exp["best_law_str"],
        "stop_reason": exp["stop_reason"], "error": exp["error"],
        "stats": json.loads(exp["stats"]) if exp["stats"] else None,
        "trajectory": json.loads(exp["trajectory"]) if exp["trajectory"] else None,
        "reference": plant["reference"], "dt": plant["dt"],
        "generations": [dict(r) for r in repo.generations(exp_id)],
        "events": [{"kind": e["kind"], "t": e["sim_time"], **json.loads(e["detail"] or "{}")}
                   for e in repo.events(exp_id)],
    })


@bp.route("/<int:exp_id>/cancel", methods=["POST"])
@login_required
def cancel(exp_id):
    exp = _get_owned(exp_id)
    if exp["status"] in ("queued", "running"):
        repo.update(exp_id, status="cancelling")
        flash("Annulation demandée.", "info")
    return redirect(url_for("experiments.detail", exp_id=exp_id))


@bp.route("/<int:exp_id>/delete", methods=["POST"])
@login_required
def delete(exp_id):
    exp = _get_owned(exp_id)
    if exp["status"] in ("queued", "running", "cancelling"):
        flash("Annulez l'expérience avant de la supprimer.", "warning")
        return redirect(url_for("experiments.detail", exp_id=exp_id))
    vms.purge("checkpoint", f"experiment:{exp_id}")
    repo.delete(exp_id)
    flash("Expérience supprimée.", "success")
    return redirect(url_for("experiments.index"))
