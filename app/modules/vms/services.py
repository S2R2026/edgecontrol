"""API publique du module VMS (utilisée par plants et experiments).

Toutes les fonctions acceptent une connexion optionnelle `conn` afin d'être
utilisables depuis un thread de fond.
"""
import json

from flask import current_app

from app.core.db import get_db
from . import crypto


def _c(conn):
    return conn if conn is not None else get_db()


# ---------------------------------------------------------------- équation (1)
def execution_time(task_length, mips):
    """φ = lg / mips  (lg en millions d'instructions → φ en secondes)."""
    if mips <= 0:
        raise ValueError("MIPS doit être > 0")
    return task_length / mips


# ---------------------------------------------------------------- infrastructure
def seed_infrastructure(cvms, svms, edges=(), conn=None):
    c = _c(conn)
    if c.execute("SELECT COUNT(*) FROM edges").fetchone()[0] == 0:
        for e in edges or [{"name": "Edge-1", "location": "", "latency_ms": 0}]:
            c.execute("INSERT INTO edges (name, location, latency_ms) VALUES (?, ?, ?)",
                      (e["name"], e.get("location", ""), float(e.get("latency_ms", 0))))
    if c.execute("SELECT COUNT(*) FROM cvms").fetchone()[0] == 0:
        for v in cvms:
            c.execute("INSERT INTO cvms (name, mips, ram_mb) VALUES (?, ?, ?)", (v["name"], v["mips"], v["ram_mb"]))
    if c.execute("SELECT COUNT(*) FROM svms").fetchone()[0] == 0:
        for s in svms:
            c.execute("INSERT INTO svms (name, capacity_mb) VALUES (?, ?)", (s["name"], s["capacity_mb"]))
    # VM sans edge (premier démarrage, ou base d'une version précédente) : réparties sur les edges
    edge_ids = [r[0] for r in c.execute("SELECT id FROM edges ORDER BY id").fetchall()]
    for table in ("cvms", "svms"):
        orphans = [r[0] for r in c.execute(f"SELECT id FROM {table} WHERE edge_id IS NULL ORDER BY id").fetchall()]
        for i, vid in enumerate(orphans):
            c.execute(f"UPDATE {table} SET edge_id = ? WHERE id = ?", (edge_ids[i % len(edge_ids)], vid))
    c.commit()


# ---------------------------------------------------------------- serveurs edge
#: Fonctions fournies par d'autres modules : () -> {edge_id: [ {id, name, link} ]}.
#: Le module plants y inscrit « quels plants sont rattachés à quel edge » pour la vue topologique,
#: sans que vms dépende de plants.
EDGE_MEMBERS = []


def list_edges(conn=None):
    return _c(conn).execute(
        """SELECT e.*, (SELECT COUNT(*) FROM cvms WHERE edge_id = e.id) AS n_cvms,
                  (SELECT COUNT(*) FROM cvms WHERE edge_id = e.id AND status = 'free') AS n_free,
                  (SELECT COUNT(*) FROM svms WHERE edge_id = e.id) AS n_svms
           FROM edges e ORDER BY e.id""").fetchall()


def get_edge(edge_id, conn=None):
    return _c(conn).execute("SELECT * FROM edges WHERE id = ?", (edge_id,)).fetchone() if edge_id else None


def add_edge(name, location="", latency_ms=0.0, description="", conn=None):
    if not name:
        raise ValueError("Nom requis")
    if not 0 <= float(latency_ms) <= 10000:
        raise ValueError("Latence entre 0 et 10 000 ms")
    c = _c(conn)
    cur = c.execute("INSERT INTO edges (name, location, latency_ms, description) VALUES (?, ?, ?, ?)",
                    (name, location, float(latency_ms), description))
    c.commit()
    return cur.lastrowid


def update_edge(edge_id, location, latency_ms, conn=None):
    if not 0 <= float(latency_ms) <= 10000:
        raise ValueError("Latence entre 0 et 10 000 ms")
    c = _c(conn)
    c.execute("UPDATE edges SET location = ?, latency_ms = ? WHERE id = ?", (location, float(latency_ms), edge_id))
    c.commit()


def delete_edge(edge_id, conn=None):
    c = _c(conn)
    if c.execute("SELECT COUNT(*) FROM cvms WHERE edge_id = ?", (edge_id,)).fetchone()[0] or \
            c.execute("SELECT COUNT(*) FROM svms WHERE edge_id = ?", (edge_id,)).fetchone()[0]:
        raise ValueError("Déplacez ou supprimez d'abord les VM de cet edge")
    c.execute("DELETE FROM edges WHERE id = ?", (edge_id,))
    c.commit()


def move_vm(kind, vm_id, edge_id, conn=None):
    table = {"cvm": "cvms", "svm": "svms"}[kind]
    c = _c(conn)
    if get_edge(edge_id, c) is None:
        raise ValueError("Edge inconnu")
    c.execute(f"UPDATE {table} SET edge_id = ? WHERE id = ?", (edge_id, vm_id))
    c.commit()


def loop_delay_steps(edge_id, dt, conn=None):
    """Retard de boucle dû au réseau, en pas de simulation : aller-retour plant → edge → plant."""
    e = get_edge(edge_id, conn)
    if e is None or not e["latency_ms"] or dt <= 0:
        return 0
    return int(round(2 * e["latency_ms"] / 1000.0 / dt))


def topology(conn=None):
    """Edges avec leurs CVM, SVM et membres (plants) déclarés par les autres modules."""
    members = {}
    for fn in EDGE_MEMBERS:
        try:
            for eid, items in fn().items():
                members.setdefault(eid, []).extend(items)
        except Exception:  # noqa: BLE001 — un module absent ne casse pas la page
            pass
    c = _c(conn)
    out = []
    for e in list_edges(c):
        out.append({"edge": e,
                    "cvms": c.execute("SELECT * FROM cvms WHERE edge_id = ? ORDER BY id", (e["id"],)).fetchall(),
                    "svms": [s for s in list_svms(c) if s["edge_id"] == e["id"]],
                    "members": members.get(e["id"], [])})
    return out


def list_cvms(conn=None):
    return _c(conn).execute("""SELECT c.*, e.name AS edge_name, e.latency_ms AS edge_latency
                               FROM cvms c LEFT JOIN edges e ON e.id = c.edge_id ORDER BY c.id""").fetchall()


def list_svms(conn=None):
    return _c(conn).execute(
        """SELECT s.*, e.name AS edge_name, COUNT(r.id) AS n_records, COALESCE(SUM(r.size_bytes),0) AS used_bytes
           FROM svms s LEFT JOIN svm_records r ON r.svm_id = s.id LEFT JOIN edges e ON e.id = s.edge_id
           GROUP BY s.id ORDER BY s.id"""
    ).fetchall()


def get_cvm(cvm_id, conn=None):
    return _c(conn).execute("SELECT * FROM cvms WHERE id = ?", (cvm_id,)).fetchone()


def add_cvm(name, mips, ram_mb, edge_id=None, conn=None):
    c = _c(conn)
    if edge_id is None:
        edge_id = c.execute("SELECT MIN(id) FROM edges").fetchone()[0]
    cur = c.execute("INSERT INTO cvms (name, mips, ram_mb, edge_id) VALUES (?, ?, ?, ?)", (name, mips, ram_mb, edge_id))
    c.commit()
    return cur.lastrowid


def add_svm(name, capacity_mb, edge_id=None, conn=None):
    c = _c(conn)
    if edge_id is None:
        edge_id = c.execute("SELECT MIN(id) FROM edges").fetchone()[0]
    cur = c.execute("INSERT INTO svms (name, capacity_mb, edge_id) VALUES (?, ?, ?)", (name, capacity_mb, edge_id))
    c.commit()
    return cur.lastrowid


def cvm_availability(conn=None):
    row = _c(conn).execute("SELECT SUM(status='free') AS free, COUNT(*) AS total FROM cvms").fetchone()
    return (row["free"] or 0), row["total"]


def allocate_cvm(plant_id, preferred_id=None, edge_id=None, conn=None):
    """Réserve une CVM libre pour un plant (la plus rapide par défaut).

    `edge_id` : préférer une CVM de cet edge (celui du plant) ; à défaut, n'importe quel edge.
    Retourne la ligne CVM ou None si aucune n'est libre. Si le plant a déjà
    une CVM, elle est réutilisée.
    """
    c = _c(conn)
    existing = c.execute("SELECT * FROM cvms WHERE plant_id = ?", (plant_id,)).fetchone()
    if existing:
        return existing
    if preferred_id:
        row = c.execute("SELECT * FROM cvms WHERE id = ? AND status = 'free'", (preferred_id,)).fetchone()
    elif edge_id:
        row = c.execute("""SELECT * FROM cvms WHERE status = 'free'
                           ORDER BY (edge_id = ?) DESC, mips DESC LIMIT 1""", (edge_id,)).fetchone()
    else:
        row = c.execute("SELECT * FROM cvms WHERE status = 'free' ORDER BY mips DESC LIMIT 1").fetchone()
    if row is None:
        return None
    c.execute("UPDATE cvms SET status = 'busy', plant_id = ? WHERE id = ? AND status = 'free'", (plant_id, row["id"]))
    c.commit()
    return get_cvm(row["id"], c)


def release_cvm(cvm_id, conn=None):
    c = _c(conn)
    c.execute("UPDATE cvms SET status = 'free', plant_id = NULL WHERE id = ?", (cvm_id,))
    c.commit()


def mark_failure(cvm_id, conn=None):
    """Panne CVM (section 4.2) : compteur incrémenté ; la CVM est « réparée » puis réinitialisée."""
    c = _c(conn)
    c.execute("UPDATE cvms SET failures = failures + 1 WHERE id = ?", (cvm_id,))
    c.commit()


# ---------------------------------------------------------------- stockage SVM
def _pick_svm(c):
    row = c.execute(
        """SELECT s.id FROM svms s LEFT JOIN svm_records r ON r.svm_id = s.id
           GROUP BY s.id ORDER BY COALESCE(SUM(r.size_bytes),0) * 1.0 / s.capacity_mb LIMIT 1"""
    ).fetchone()
    if row is None:
        raise RuntimeError("Aucune SVM disponible")
    return row["id"]


def store(namespace, owner_ref, payload, conn=None):
    c = _c(conn)
    text = payload if isinstance(payload, str) else json.dumps(payload)
    cur = c.execute(
        "INSERT INTO svm_records (svm_id, namespace, owner_ref, payload, size_bytes) VALUES (?, ?, ?, ?, ?)",
        (_pick_svm(c), namespace, owner_ref, text, len(text.encode())),
    )
    c.commit()
    return cur.lastrowid


def load_latest(namespace, owner_ref, conn=None, as_json=True):
    row = _c(conn).execute(
        "SELECT payload FROM svm_records WHERE namespace = ? AND owner_ref = ? ORDER BY id DESC LIMIT 1",
        (namespace, owner_ref),
    ).fetchone()
    if row is None:
        return None
    return json.loads(row["payload"]) if as_json else row["payload"]


def purge(namespace, owner_ref, keep_last=0, conn=None):
    c = _c(conn)
    if keep_last:
        c.execute(
            """DELETE FROM svm_records WHERE namespace = ? AND owner_ref = ? AND id NOT IN
               (SELECT id FROM svm_records WHERE namespace = ? AND owner_ref = ? ORDER BY id DESC LIMIT ?)""",
            (namespace, owner_ref, namespace, owner_ref, keep_last),
        )
    else:
        c.execute("DELETE FROM svm_records WHERE namespace = ? AND owner_ref = ?", (namespace, owner_ref))
    c.commit()


# ---------------------------------------------------------------- identité plant
def issue_plant_keys(idp, conn=None):
    """Génère la paire de clés du plant ; la clé privée est chiffrée et stockée en SVM.

    Retourne (private_pem, public_pem) : la clé privée est remise une seule fois
    à l'utilisateur (« la CVM délivre la clé privée correspondant à l'identité »).
    """
    priv, pub = crypto.generate_keypair()
    store("key", f"plant:{idp}", crypto.encrypt(current_app.config["SECRET_KEY"], priv), conn=conn)
    return priv, pub


def sign_command(idp, message: bytes, conn=None):
    token = load_latest("key", f"plant:{idp}", conn=conn, as_json=False)
    if token is None:
        raise KeyError("Clé privée introuvable en SVM")
    priv = crypto.decrypt(current_app.config["SECRET_KEY"], token)
    return crypto.sign(priv, message)
