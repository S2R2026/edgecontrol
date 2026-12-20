"""Décorateurs d'accès et protection CSRF (sans dépendance externe).

`g.user` est rempli par le module `auth` (hook before_app_request).
"""
import functools
import secrets

from flask import abort, flash, g, redirect, request, session, url_for


def login_required(view):
    @functools.wraps(view)
    def wrapped(*args, **kwargs):
        if g.get("user") is None:
            flash("Veuillez vous connecter.", "warning")
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)
    return wrapped


def admin_required(view):
    @functools.wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if g.user["role"] != "admin":
            abort(403)
        return view(*args, **kwargs)
    return wrapped


def is_admin():
    return g.get("user") is not None and g.user["role"] == "admin"


def can_access(owner_id):
    """Un utilisateur voit ses ressources ; l'admin voit tout."""
    return is_admin() or (g.get("user") is not None and g.user["id"] == owner_id)


def csrf_token():
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_hex(16)
    return session["_csrf"]


def init_app(app):
    app.jinja_env.globals["csrf_token"] = csrf_token
    app.jinja_env.globals["is_admin"] = is_admin

    @app.before_request
    def _check_csrf():
        if request.method == "POST" and not app.config.get("TESTING"):
            sent = request.form.get("_csrf") or request.headers.get("X-CSRF-Token")
            if not sent or sent != session.get("_csrf"):
                abort(400, "Jeton CSRF invalide")
