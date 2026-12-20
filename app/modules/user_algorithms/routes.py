import json
import os

from flask import Blueprint, abort, current_app, flash, g, redirect, render_template, request, send_from_directory, url_for

from app.core.security import can_access, login_required
from app.modules.plants import repository as plants_repo
from . import protocol, services

bp = Blueprint("user_algorithms", __name__, template_folder="templates")
EXAMPLES = os.path.join(os.path.dirname(__file__), "examples")


def _owned(algo_id):
    row = services.get(algo_id)
    if row is None:
        abort(404)
    if row["owner_id"] != g.user["id"]:
        abort(403)
    return row


def _page(edit=None, result=None):
    rows = services.list_for(g.user["id"])
    return render_template(
        "user_algorithms/index.html", algos=rows, edit=edit, edit_spec=json.loads(edit["spec"]) if edit else None,
        params_to_text=services.params_to_text, plants=plants_repo.list_for(g.user), result=result,
        python_allowed=services.python_allowed(g.user), protocol_doc=protocol.__doc__,
        examples=sorted(os.listdir(EXAMPLES)),
        private_allowed=bool(current_app.config.get("ALLOW_PRIVATE_ALGO_URLS")),
    )


@bp.route("/")
@login_required
def index():
    return _page()


@bp.route("/save", methods=["POST"])
@bp.route("/<int:algo_id>/save", methods=["POST"])
@login_required
def save(algo_id=None):
    if algo_id:
        _owned(algo_id)
    try:
        new_id = services.save(g.user, request.form, request.files.get("file"), algo_id)
        flash(f"Algorithme enregistré : utilisable dans les pipelines sous « user:{new_id} ».", "success")
    except (services.AlgoError, protocol.ProtocolError, ValueError, UnicodeDecodeError) as e:
        flash(str(e), "danger")
    return redirect(url_for("user_algorithms.index"))


@bp.route("/<int:algo_id>/edit")
@login_required
def edit(algo_id):
    return _page(edit=_owned(algo_id))


@bp.route("/<int:algo_id>/delete", methods=["POST"])
@login_required
def delete(algo_id):
    _owned(algo_id)
    services.delete(algo_id)
    flash("Algorithme supprimé.", "success")
    return redirect(url_for("user_algorithms.index"))


@bp.route("/<int:algo_id>/test", methods=["POST"])
@login_required
def test(algo_id):
    _owned(algo_id)
    plant = plants_repo.get(request.form.get("plant_id", type=int) or 0)
    if plant is None or not can_access(plant["owner_id"]):
        flash("Choisissez un de vos plants.", "danger")
        return redirect(url_for("user_algorithms.index"))
    try:
        result = services.test_run(g.user["id"], algo_id, plant, request.form.get("iterations", 5, type=int))
        flash(f"Essai terminé : θ = {result['best_cost']:.4g} en {result['duration_ms']} ms.", "success")
    except Exception as e:  # noqa: BLE001 — l'erreur est montrée à l'auteur de l'algorithme
        flash(f"Essai en échec : {type(e).__name__}: {e}", "danger")
    return redirect(url_for("user_algorithms.index") + f"#algo-{algo_id}")


@bp.route("/guide")
@login_required
def guide():
    """Guide du développeur : comment structurer un algorithme pour la plateforme."""
    from app.modules.algorithms.base import COMMON_STOP
    from .engines import AskTellAlgorithm, TemplateAlgorithm
    return render_template("user_algorithms/guide.html", req_fields=protocol.REQUEST_FIELDS,
                           resp_fields=protocol.RESPONSE_FIELDS, limits=_limits(),
                           ask_params=AskTellAlgorithm.params, tpl_params=TemplateAlgorithm.params,
                           common=[p.name for p in COMMON_STOP], python_allowed=services.python_allowed(g.user),
                           example_request=json.dumps(_example_request(), indent=2, ensure_ascii=False))


def _limits():
    return {"laws": protocol.MAX_LAWS, "state_kb": protocol.MAX_STATE_BYTES // 1024,
            "response_kb": protocol.MAX_RESPONSE_BYTES // 1024, "code_kb": services.MAX_CODE // 1024}


def _example_request():
    return {"protocol": protocol.PROTOCOL, "action": "propose", "iteration": 3, "n": 6,
            "variables": ["e", "a0", "a1", "ie", "de"], "functions": ["sin", "cos", "exp", "log", "tan"],
            "plant": {"dynamics": "mass_spring", "reference": 1.0, "state_dim": 2, "open_loop_unstable": False,
                      "step_gain_estimate": 0.5, "oscillatory": True},
            "history": [{"expr": "((6 * e) + (2 * ie)) - (2 * a1)", "cost": 0.0794},
                        {"expr": "((4 * e) + ie) + (0.5 * de)", "cost": 0.0832}],
            "params": {}, "state": {"scale": 0.7}}


@bp.route("/protocol/edge-algo-1.schema.json")
@login_required
def schema():
    return current_app.response_class(json.dumps(protocol.json_schema(), indent=2, ensure_ascii=False),
                                      mimetype="application/json")


@bp.route("/api/check-response", methods=["POST"])
@login_required
def check_response():
    """Vérifie une réponse collée dans le guide, exactement comme la plateforme le fera."""
    from flask import jsonify
    from app.modules.control_law import ParseError, parse
    text = (request.get_json(force=True, silent=True) or {}).get("text", "")
    try:
        data = json.loads(text)
    except ValueError as e:
        return jsonify({"ok": False, "error": f"JSON invalide : {e}"})
    try:
        resp = protocol.check_response(data)
    except protocol.ProtocolError as e:
        return jsonify({"ok": False, "error": str(e)})
    report = []
    for law in resp["laws"]:
        try:
            report.append({"law": law, "ok": True, "parsed": str(parse(law))})
        except ParseError as e:
            report.append({"law": law, "ok": False, "error": str(e)})
    truncated = len(data.get("laws", [])) > len(resp["laws"])
    return jsonify({"ok": True, "laws": report, "done": resp["done"], "has_state": resp["state"] is not None,
                    "truncated": truncated})


@bp.route("/examples/<path:name>")
@login_required
def example(name):
    if name not in os.listdir(EXAMPLES):
        abort(404)
    return send_from_directory(EXAMPLES, name, as_attachment=True)
