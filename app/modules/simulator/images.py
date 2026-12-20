"""Images téléversées pour l'espace de simulation (arrière-plans, photos de plants).

Seuls les formats raster sont acceptés (PNG, JPEG, GIF, WebP), reconnus par leur signature
binaire et non par l'extension ; SVG est refusé car il peut contenir du script.
"""
from app.core.db import get_db

MAX_BYTES = 2 * 1024 * 1024
MAX_PER_USER = 30
SIGNATURES = [
    (b"\x89PNG\r\n\x1a\n", "image/png"),
    (b"\xff\xd8\xff", "image/jpeg"),
    (b"GIF87a", "image/gif"),
    (b"GIF89a", "image/gif"),
]


class ImageError(ValueError):
    pass


def detect(data):
    for sig, mime in SIGNATURES:
        if data.startswith(sig):
            return mime
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


def list_for(owner_id):
    return get_db().execute("SELECT id, name, mime, size_bytes, created_at FROM sim_images WHERE owner_id = ? "
                            "ORDER BY id DESC", (owner_id,)).fetchall()


def get(image_id):
    return get_db().execute("SELECT * FROM sim_images WHERE id = ?", (image_id,)).fetchone()


def save(owner_id, name, data):
    if len(data) > MAX_BYTES:
        raise ImageError("Image trop lourde (2 Mo maximum)")
    mime = detect(data)
    if mime is None:
        raise ImageError("Format non reconnu : PNG, JPEG, GIF ou WebP uniquement")
    c = get_db()
    if c.execute("SELECT COUNT(*) FROM sim_images WHERE owner_id = ?", (owner_id,)).fetchone()[0] >= MAX_PER_USER:
        raise ImageError(f"{MAX_PER_USER} images au maximum : supprimez-en une")
    iid = c.execute("INSERT INTO sim_images (owner_id, name, mime, data, size_bytes) VALUES (?,?,?,?,?)",
                    (owner_id, name[:80], mime, data, len(data))).lastrowid
    c.commit()
    return iid


def delete(image_id):
    c = get_db()
    c.execute("DELETE FROM sim_images WHERE id = ?", (image_id,))
    c.commit()
