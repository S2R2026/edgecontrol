from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.core.security import admin_required, login_required
from . import services

bp = Blueprint("vms", __name__, template_folder="templates")


def _done(msg):
    flash(msg, "success")
    return redirect(url_for("vms.index"))


def _guard(fn):
    try:
        return fn()
    except Exception as e:  # noqa: BLE001 — message affiché à l'administrateur
        flash(f"Erreur : {e}", "danger")
        return redirect(url_for("vms.index"))


@bp.route("/")
@login_required
def index():
    return render_template("vms/index.html", topo=services.topology(), edges=services.list_edges(),
                           cvms=services.list_cvms(), svms=services.list_svms())


@bp.route("/edge", methods=["POST"])
@admin_required
def add_edge():
    f = request.form
    return _guard(lambda: (services.add_edge(f["name"].strip(), f.get("location", "").strip(),
                                             float(f.get("latency_ms") or 0), f.get("description", "").strip()),
                           _done("Edge ajouté."))[1])


@bp.route("/edge/<int:edge_id>", methods=["POST"])
@admin_required
def edit_edge(edge_id):
    f = request.form
    return _guard(lambda: (services.update_edge(edge_id, f.get("location", "").strip(), float(f.get("latency_ms") or 0)),
                           _done("Edge mis à jour."))[1])


@bp.route("/edge/<int:edge_id>/delete", methods=["POST"])
@admin_required
def delete_edge(edge_id):
    return _guard(lambda: (services.delete_edge(edge_id), _done("Edge supprimé."))[1])


@bp.route("/cvm", methods=["POST"])
@admin_required
def add_cvm():
    f = request.form
    return _guard(lambda: (services.add_cvm(f["name"].strip(), float(f["mips"]), int(f["ram_mb"]),
                                            int(f["edge_id"]) if f.get("edge_id") else None), _done("CVM ajoutée."))[1])


@bp.route("/svm", methods=["POST"])
@admin_required
def add_svm():
    f = request.form
    return _guard(lambda: (services.add_svm(f["name"].strip(), int(f["capacity_mb"]),
                                            int(f["edge_id"]) if f.get("edge_id") else None), _done("SVM ajoutée."))[1])


@bp.route("/<kind>/<int:vm_id>/move", methods=["POST"])
@admin_required
def move(kind, vm_id):
    if kind not in ("cvm", "svm"):
        return redirect(url_for("vms.index"))
    return _guard(lambda: (services.move_vm(kind, vm_id, int(request.form["edge_id"])), _done("VM déplacée."))[1])


@bp.route("/cvm/<int:cvm_id>/release", methods=["POST"])
@admin_required
def release(cvm_id):
    services.release_cvm(cvm_id)
    return _done("CVM libérée.")
