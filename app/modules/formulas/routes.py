import json

from flask import Blueprint, abort, flash, g, jsonify, redirect, render_template, request, url_for

from app.core.security import can_access, login_required
from app.modules.plants import repository as plants_repo
from . import services
from .expr import FUNCTIONS, FormulaError
from .kinds import AGGREGATES, KINDS, WINDOWS
from .library import LIBRARY

bp = Blueprint("formulas", __name__, template_folder="templates")


def _owned(fid):
    row = services.get(fid)
    if row is None:
        abort(404)
    if not can_access(row["owner_id"]):
        abort(403)
    return row


def _kind(k):
    return k if k in KINDS else "law"


def _page(kind, raw=None, row=None, name="", description=""):
    return render_template(
        "formulas/index.html", kind=kind, kinds=KINDS, kdef=KINDS[kind], library=LIBRARY.get(kind, {}),
        builtin=services.builtin_catalog(kind, g.user["id"]),
        mine=[{"row": r, "summary": KINDS[r["kind"]].summary(json.loads(r["spec"])), "usage": services.usage(r)}
              for r in services.list_for(g.user["id"], kind)],
        counts={k: len(services.list_for(g.user["id"], k)) for k in KINDS},
        raw=raw or {}, edit=row, name=name, description=description, functions=sorted(FUNCTIONS),
        aggregates=AGGREGATES, windows=WINDOWS, plants=plants_repo.list_for(g.user))


@bp.route("/")
@login_required
def index():
    kind = _kind(request.args.get("kind"))
    src = request.args.get("from")
    if src and src in LIBRARY.get(kind, {}):
        item = LIBRARY[kind][src]
        return _page(kind, raw=item["raw"], name=item["name"] + " (copie)", description=item["description"])
    return _page(kind)


@bp.route("/<int:fid>/edit")
@login_required
def edit(fid):
    row = _owned(fid)
    return _page(row["kind"], raw=json.loads(row["raw"]), row=row, name=row["name"], description=row["description"])


@bp.route("/save", methods=["POST"])
@bp.route("/<int:fid>/save", methods=["POST"])
@login_required
def save(fid=None):
    row = _owned(fid) if fid else None
    kind = row["kind"] if row else _kind(request.form.get("kind"))
    raw = {f[0]: request.form.get(f[0], "") for f in KINDS[kind].fields}
    try:
        new_id = services.save(g.user["id"] if not row else row["owner_id"], kind, request.form.get("name"),
                               request.form.get("description"), raw, fid)
    except FormulaError as e:
        flash(str(e), "danger")
        return _page(kind, raw=raw, row=row, name=request.form.get("name", ""), description=request.form.get("description", ""))
    flash(f"Formule enregistrée : user:{new_id}.", "success")
    return redirect(url_for("formulas.index", kind=kind))


@bp.route("/<int:fid>/delete", methods=["POST"])
@login_required
def delete(fid):
    row = _owned(fid)
    try:
        services.delete(row)
        flash("Formule supprimée.", "success")
    except FormulaError as e:
        flash(str(e), "danger")
    return redirect(url_for("formulas.index", kind=row["kind"]))


@bp.route("/api/check", methods=["POST"])
@login_required
def api_check():
    """Vérifie une formule saisie et renvoie un aperçu (rien n'est enregistré)."""
    data = request.get_json(force=True, silent=True) or {}
    kind = _kind(data.get("kind"))
    raw = {f[0]: str(data.get("raw", {}).get(f[0], "")) for f in KINDS[kind].fields}
    plant = plants_repo.get(int(data.get("plant_id") or 0)) if data.get("plant_id") else None
    if plant is not None and not can_access(plant["owner_id"]):
        plant = None
    try:
        spec = KINDS[kind].validate(raw)
        services.smoke_test(kind, spec)
        return jsonify({"ok": True, "summary": KINDS[kind].summary(spec), "preview": services.preview(kind, spec, plant)})
    except FormulaError as e:
        return jsonify({"ok": False, "error": str(e)})
