"""Configurations LLM par utilisateur et client unifié."""
import json
import re
import time

from flask import current_app

from app.core.db import get_db
from app.modules.vms import crypto
from .providers import PROVIDERS, LLMError

LOCAL_DEFAULT = {"id": None, "name": "Simulateur local", "provider": "local_sim", "model": "expert-rules-v1",
                 "base_url": None, "api_key_enc": None, "temperature": 0.0, "max_tokens": 1024, "timeout_s": 10,
                 "owner_id": None}


def _c(conn):
    return conn if conn is not None else get_db()


# ---------------------------------------------------------------- dépôt
def list_for(user_id, conn=None):
    return _c(conn).execute("SELECT * FROM llm_configs WHERE owner_id = ? ORDER BY id", (user_id,)).fetchall()


def get(config_id, conn=None):
    return _c(conn).execute("SELECT * FROM llm_configs WHERE id = ?", (config_id,)).fetchone()


def save(owner_id, form, config_id=None, conn=None):
    provider = form.get("provider", "local_sim")
    prov = PROVIDERS.get(provider)
    model = (form.get("model") or "").strip() or (prov.suggested_models[0] if prov.suggested_models else "")
    if not model:
        raise ValueError("Modèle requis")
    temperature = min(max(float(form.get("temperature") or 0.2), 0.0), 2.0)
    max_tokens = min(max(int(form.get("max_tokens") or 1024), 64), 32000)
    timeout_s = min(max(int(form.get("timeout_s") or 60), 5), 600)
    base_url = (form.get("base_url") or "").strip() or None
    if base_url and not re.match(r"^https?://", base_url):
        raise ValueError("L'URL doit commencer par http:// ou https://")
    key = (form.get("api_key") or "").strip()
    c = _c(conn)
    secret = current_app.config["SECRET_KEY"]
    if config_id:
        row = get(config_id, c)
        enc = crypto.encrypt(secret, key) if key else row["api_key_enc"]
        c.execute("""UPDATE llm_configs SET name=?, provider=?, model=?, base_url=?, api_key_enc=?, temperature=?,
                     max_tokens=?, timeout_s=? WHERE id=?""",
                  (form.get("name") or model, provider, model, base_url, enc, temperature, max_tokens, timeout_s, config_id))
    else:
        if prov.needs_key and not key:
            raise ValueError("Ce fournisseur demande une clé API")
        c.execute("""INSERT INTO llm_configs (owner_id, name, provider, model, base_url, api_key_enc, temperature,
                     max_tokens, timeout_s) VALUES (?,?,?,?,?,?,?,?,?)""",
                  (owner_id, form.get("name") or model, provider, model, base_url,
                   crypto.encrypt(secret, key) if key else None, temperature, max_tokens, timeout_s))
    c.commit()


def delete(config_id, conn=None):
    c = _c(conn)
    c.execute("DELETE FROM llm_configs WHERE id = ?", (config_id,))
    c.commit()


def recent_calls(user_id, limit=20, conn=None):
    return _c(conn).execute("SELECT * FROM llm_calls WHERE owner_id = ? ORDER BY id DESC LIMIT ?",
                            (user_id, limit)).fetchall()


# ---------------------------------------------------------------- client
class LLMClient:
    def __init__(self, row, secret, owner_id=None, purpose=None):
        self.row = dict(row)
        self.provider = PROVIDERS.get(self.row["provider"])()
        self.owner_id = owner_id or self.row.get("owner_id")
        self.purpose = purpose
        self.cfg = {"model": self.row["model"], "base_url": self.row["base_url"],
                    "api_key": crypto.decrypt(secret, self.row["api_key_enc"]) if self.row["api_key_enc"] else None,
                    "temperature": self.row["temperature"], "max_tokens": self.row["max_tokens"],
                    "timeout_s": self.row["timeout_s"]}

    @property
    def label(self):
        return f"{self.provider.label} · {self.row['model']}"

    def complete(self, system, user, seed=None):
        t0, ok, err = time.time(), True, None
        try:
            return self.provider.complete(self.cfg, system, user, seed=seed)
        except Exception as e:  # noqa: BLE001
            ok, err = False, str(e)[:500]
            raise LLMError(err) from e
        finally:
            self._log(int((time.time() - t0) * 1000), ok, err)

    def complete_json(self, system, user, seed=None):
        text = self.complete(system + "\nRespond with a single JSON object and nothing else.", user, seed=seed)
        return extract_json(text)

    def _log(self, ms, ok, err):
        try:
            c = get_db()
            c.execute("""INSERT INTO llm_calls (config_id, owner_id, provider, model, purpose, latency_ms, ok, error)
                         VALUES (?,?,?,?,?,?,?,?)""",
                      (self.row["id"], self.owner_id, self.row["provider"], self.row["model"], self.purpose, ms,
                       int(ok), err))
            c.commit()
        except Exception:  # noqa: BLE001 — le journal ne doit jamais casser un appel
            pass


def extract_json(text):
    """Premier objet JSON équilibré trouvé dans la réponse (les LLM ajoutent parfois du texte)."""
    if text is None:
        raise LLMError("Réponse vide")
    text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M)
    start = text.find("{")
    while start != -1:
        depth, in_str, esc = 0, False, False
        for i in range(start, len(text)):
            ch = text[i]
            if in_str:
                esc = (ch == "\\") and not esc
                if ch == '"' and not esc:
                    in_str = False
                continue
            if ch == '"':
                in_str = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    try:
                        return json.loads(text[start:i + 1])
                    except ValueError:
                        break
        start = text.find("{", start + 1)
    raise LLMError(f"Aucun JSON valide dans la réponse : {text[:200]!r}")


def get_client(config_id, owner_id, purpose=None, conn=None):
    """Client pour une configuration de l'utilisateur ; None/absente → simulateur local."""
    row = get(config_id, conn) if config_id else None
    if row is not None and row["owner_id"] != owner_id:
        raise PermissionError("Configuration LLM d'un autre utilisateur")
    return LLMClient(row or LOCAL_DEFAULT, current_app.config["SECRET_KEY"], owner_id=owner_id, purpose=purpose)
