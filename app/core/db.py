"""Accès SQLite (bibliothèque standard).

Chaque module déclare son propre schéma SQL (BaseModule.schema) ; le noyau
l'exécute au démarrage. Les dépôts (repository.py) de chaque module utilisent
`get_db()` dans une requête HTTP, ou `connect()` dans un thread de fond.
"""
import json
import sqlite3

from flask import current_app, g

_schemas = []


def register_schema(sql):
    _schemas.append(sql)


def connect(path=None):
    path = path or current_app.config["DATABASE"]
    conn = sqlite3.connect(path, timeout=30, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    if path != ":memory:":
        conn.execute("PRAGMA journal_mode = WAL")
    return conn


def get_db():
    """Connexion propre au contexte courant (requête ou thread avec app_context)."""
    if "db" not in g:
        g.db = connect()
    return g.db


def close_db(_exc=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def init_schemas(app):
    with app.app_context():
        conn = connect()
        for sql in _schemas:
            conn.executescript(sql)
        conn.commit()
        conn.close()


def init_app(app):
    _schemas.clear()
    app.teardown_appcontext(close_db)


def ensure_columns(table, columns, conn=None):
    """Ajoute les colonnes manquantes d'une table existante (mise à jour d'une base créée
    par une version précédente). `columns` = {nom: "TYPE DEFAULT ..."}. Idempotent."""
    c = conn or get_db()
    existing = {r[1] for r in c.execute(f"PRAGMA table_info({table})").fetchall()}
    for name, ddl in columns.items():
        if name not in existing:
            c.execute(f"ALTER TABLE {table} ADD COLUMN {name} {ddl}")
    c.commit()


# ---- petits utilitaires partagés -------------------------------------------
def query(sql, args=(), one=False):
    cur = get_db().execute(sql, args)
    rows = cur.fetchall()
    cur.close()
    return (rows[0] if rows else None) if one else rows


def execute(sql, args=()):
    conn = get_db()
    cur = conn.execute(sql, args)
    conn.commit()
    return cur.lastrowid


def to_json(obj):
    return json.dumps(obj, separators=(",", ":"))


def from_json(text, default=None):
    if text is None or text == "":
        return default
    return json.loads(text)
