from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for

from app.core.security import admin_required
from . import repository as repo

bp = Blueprint("auth", __name__, template_folder="templates")


def load_current_user():
    uid = session.get("user_id")
    g.user = repo.get(uid) if uid else None


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        email = request.form.get("email", "").strip()
        if len(username) < 3 or len(password) < 6:
            flash("Nom ≥ 3 caractères et mot de passe ≥ 6 caractères.", "danger")
        elif repo.by_username(username):
            flash("Ce nom d'utilisateur existe déjà.", "danger")
        else:
            uid = repo.create(username, password, email)
            session.clear()
            session["user_id"] = uid
            flash("Compte créé.", "success")
            return redirect(url_for("core.index"))
    return render_template("auth/register.html")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = repo.verify(request.form.get("username", ""), request.form.get("password", ""))
        if user:
            session.clear()
            session["user_id"] = user["id"]
            nxt = request.args.get("next", "")
            return redirect(nxt if nxt.startswith("/") and not nxt.startswith("//") else url_for("core.index"))
        flash("Identifiants invalides.", "danger")
    return render_template("auth/login.html")


@bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("auth.login"))


@bp.route("/users")
@admin_required
def users():
    return render_template("auth/users.html", users=repo.all_users())


@bp.route("/users/<int:user_id>/role", methods=["POST"])
@admin_required
def change_role(user_id):
    if user_id == g.user["id"]:
        flash("Vous ne pouvez pas modifier votre propre rôle.", "warning")
    else:
        repo.set_role(user_id, request.form["role"])
        flash("Rôle mis à jour.", "success")
    return redirect(url_for("auth.users"))

