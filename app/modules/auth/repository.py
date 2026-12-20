from werkzeug.security import check_password_hash, generate_password_hash

from app.core.db import execute, query

ROLES = ("admin", "operator")


def get(user_id):
    return query("SELECT * FROM users WHERE id = ?", (user_id,), one=True)


def by_username(username):
    return query("SELECT * FROM users WHERE username = ?", (username,), one=True)


def all_users():
    return query("SELECT * FROM users ORDER BY id")


def count():
    return query("SELECT COUNT(*) AS n FROM users", one=True)["n"]


def create(username, password, email="", role=None):
    if role is None:
        role = "admin" if count() == 0 else "operator"
    if role not in ROLES:
        raise ValueError("Rôle invalide")
    return execute(
        "INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, ?)",
        (username, email, generate_password_hash(password), role),
    )


def verify(username, password):
    user = by_username(username)
    if user and check_password_hash(user["password_hash"], password):
        return user
    return None


def set_role(user_id, role):
    if role not in ROLES:
        raise ValueError("Rôle invalide")
    execute("UPDATE users SET role = ? WHERE id = ?", (role, user_id))
