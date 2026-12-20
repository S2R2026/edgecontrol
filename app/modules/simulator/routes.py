from flask import Blueprint, Response, abort, flash, g, jsonify, redirect, render_template, request, url_for

from app.core.security import login_required
from app.modules.plants import dynamics as dyn
from app.modules.plants import repository as plants_repo
from . import images, services

bp = Blueprint("simulator", __name__, template_folder="templates", static_folder="static")


@bp.route("/")
@login_required
def index():
    plant_id = request.args.get("plant_id", type=int)
    plants = plants_repo.list_for(g.user)
    return render_template(
        "simulator/index.html", plants=plants, plant_id=plant_id,
        library=services.law_library(g.user, plant_id),
        dynamics={n: {"label": c.label, "description": c.description, "defaults": c.defaults} for n, c in dyn.DYNAMICS.items()},
        law_a=request.args.get("law_a") or ("" if request.args.get("expr_a") else (f"plant:{plant_id}" if plant_id else "")),
        expr_a=request.args.get("expr_a", ""), scenario_id=request.args.get("scenario", ""),
        images=images.list_for(g.user["id"]),
        plant_info={p["id"]: {"reference": p["reference"], "dt": p["dt"], "duration": round(p["steps"] * p["dt"], 3),
                              "noise": p["noise"], "dynamics": p["dynamics"]} for p in plants},
    )


@bp.route("/api/run", methods=["POST"])
@login_required
def api_run():
    try:
        return jsonify(services.run(request.get_json(force=True) or {}))
    except services.SimError as e:
        return jsonify({"error": str(e)}), 400


# ---------------------------------------------------------------- images de scène
@bp.route("/images", methods=["POST"])
@login_required
def image_upload():
    f = request.files.get("image")
    try:
        if f is None or not f.filename:
            raise images.ImageError("Choisissez une image")
        iid = images.save(g.user["id"], request.form.get("name") or f.filename, f.read())
        flash("Image ajoutée : choisissez-la dans « Arrière-plan ».", "success")
    except images.ImageError as e:
        flash(str(e), "danger")
        iid = None
    return redirect(url_for("simulator.index", plant_id=request.form.get("plant_id") or None, bg=iid))


@bp.route("/images/<int:image_id>")
@login_required
def image_get(image_id):
    row = images.get(image_id)
    if row is None or row["owner_id"] != g.user["id"]:
        abort(404)
    return Response(row["data"], mimetype=row["mime"],
                    headers={"X-Content-Type-Options": "nosniff", "Cache-Control": "private, max-age=3600",
                             "Content-Security-Policy": "default-src 'none'"})


@bp.route("/images/<int:image_id>/delete", methods=["POST"])
@login_required
def image_delete(image_id):
    row = images.get(image_id)
    if row is None or row["owner_id"] != g.user["id"]:
        abort(404)
    images.delete(image_id)
    flash("Image supprimée.", "success")
    return redirect(url_for("simulator.index"))
