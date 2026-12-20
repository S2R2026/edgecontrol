import json

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from app.core.security import can_access, login_required
from app.modules.control_law import Node
from app.modules.vms import services as vms
from . import actuators as act
from . import dynamics as dyn
from . import repository as repo
from . import services

bp = Blueprint("plants", __name__, template_folder="templates", static_folder="static")


def _get_owned(plant_id):
    plant = repo.get(plant_id)
    if plant is None:
        abort(404)
    if not can_access(plant["owner_id"]):
        abort(403)
    return plant


@bp.route("/")
@login_required
def index():
    return render_template("plants/index.html", plants=repo.list_for(g.user))


@bp.route("/new", methods=["GET", "POST"])
@login_required
def new():
    if request.method == "POST":
        try:
            plant_id, private_pem, source = services.register_plant(g.user["id"], request.form)
        except (services.RegistrationError, ValueError, KeyError) as e:
            flash(str(e), "danger")
        else:
            flash(f"Plant enregistré. Modèle d'apprentissage : {source}.", "success")
            # la clé privée n'est montrée qu'une seule fois
            return render_template("plants/registered.html", plant=repo.get(plant_id), private_pem=private_pem)
    return render_template("plants/new.html", dynamics=dyn.available(g.user["id"]), edges=vms.list_edges(),
                           actuators=act.describe(g.user["id"]))


@bp.route("/<int:plant_id>")
@login_required
def detail(plant_id):
    plant = _get_owned(plant_id)
    ol_alphas, _ = services.open_loop(plant)
    law_str, cl = None, None
    if plant["learning_model"]:
        tree = json.loads(plant["learning_model"])
        law_str = str(Node.from_dict(tree))
        a, s = services.simulate_law(plant, tree)
        cl = {"alpha": [x[0] for x in a], "sigma": s}
    t = [round(k * plant["dt"], 3) for k in range(1, plant["steps"] + 1)]
    try:
        dyn_cls = dyn.get_class(plant["dynamics"])
    except Exception:  # noqa: BLE001 — formule supprimée entre-temps
        dyn_cls = type("Missing", (), {"label": plant["dynamics"], "description": "dynamique introuvable", "defaults": {}})
    chain = json.loads(plant["actuators"] or "[]")
    return render_template(
        "plants/detail.html", plant=plant, params=json.loads(plant["params"]),
        dyn_cls=dyn_cls, law_str=law_str, chain=chain, chain_label=act.chain_label(chain),
        edge=vms.get_edge(plant["edge_id"]), edges=vms.list_edges(), actuators=act.describe(plant["owner_id"]),
        delay_steps=vms.loop_delay_steps(plant["edge_id"], plant["dt"]),
        chart={"t": t, "open": [x[0] for x in ol_alphas], "closed": cl, "ref": plant["reference"]},
        ref_table=services.reference_table(plant, every=max(plant["steps"] // 10, 1)),
    )


@bp.route("/<int:plant_id>/config", methods=["POST"])
@login_required
def config(plant_id):
    plant = _get_owned(plant_id)
    try:
        services.update_config(plant, plant["owner_id"], request.form)
        flash("Configuration du plant mise à jour.", "success")
    except (services.RegistrationError, ValueError, KeyError) as e:
        flash(str(e), "danger")
    return redirect(url_for("plants.detail", plant_id=plant_id))


@bp.route("/<int:plant_id>/delete", methods=["POST"])
@login_required
def delete(plant_id):
    _get_owned(plant_id)
    try:
        repo.delete(plant_id)
        flash("Plant supprimé.", "success")
    except Exception:
        flash("Impossible de supprimer : des expériences y sont liées.", "danger")
    return redirect(url_for("plants.index"))
