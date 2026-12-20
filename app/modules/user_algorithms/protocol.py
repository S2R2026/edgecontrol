"""Protocole « edge-algo/1 » entre la plateforme et un algorithme externe.

À chaque itération la plateforme envoie (POST JSON pour une API, stdin pour un script) :

    {
      "protocol": "edge-algo/1",
      "action": "propose",
      "iteration": 3,                      # 0 = première demande
      "n": 6,                              # nombre de lois souhaitées
      "variables": ["e", "ie", "de", "a0", "a1"],
      "functions": ["sin", "cos", "exp", "log", "tan"],
      "plant": {"dynamics": "mass_spring", "open_loop_unstable": false, ...},
      "history": [{"expr": "4*e + 1*ie", "cost": 0.083}, ...],   # meilleures lois, coût croissant
      "params": {...},                     # paramètres statiques saisis par l'utilisateur
      "state": {...}                       # état opaque renvoyé par l'appel précédent
    }

et attend :

    {"laws": ["5*e + 2*ie + 1.5*de", ...], "state": {...}, "done": false}

La plateforme simule chaque loi et calcule son coût θ ; l'algorithme externe ne voit que
les expressions et les coûts. `state` lui permet de garder une mémoire entre deux appels
(il est sauvegardé dans les checkpoints). `done: true` arrête l'algorithme.
"""
import ipaddress
import json
import os
import socket
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request

PROTOCOL = "edge-algo/1"
MAX_RESPONSE_BYTES = 256 * 1024
MAX_LAWS = 50
MAX_STATE_BYTES = 64 * 1024

# ---------------------------------------------------------------- spécification (source unique)
# Ces deux listes alimentent la page « Guide du développeur » et le schéma JSON téléchargeable :
# modifier le protocole = modifier ces listes, check_response et AskTellAlgorithm._request.
# (nom, type JSON, obligatoire, description)
REQUEST_FIELDS = [
    ("protocol", "string", True, "toujours « edge-algo/1 » ; refusez une autre valeur"),
    ("action", "string", True, "toujours « propose » dans cette version"),
    ("iteration", "integer", True, "0 au premier appel, puis 1, 2, … (une itération = un appel)"),
    ("n", "integer", True, "nombre de lois souhaitées (paramètre « candidates », 1 à 50)"),
    ("variables", "array<string>", True, "variables utilisables dans les lois : e, a0…aN (selon le plant), ie, de"),
    ("functions", "array<string>", True, "fonctions utilisables : sin, cos, exp, log, tan"),
    ("plant", "object", True, "résumé du plant : dynamique, référence, dimension, instabilité en boucle ouverte, gain estimé, oscillations"),
    ("history", "array<{expr, cost}>", True, "meilleures lois déjà évaluées, coût θ croissant (au plus « keep » lois) ; vide au début"),
    ("params", "object", True, "paramètres statiques saisis par l'utilisateur pour cet algorithme ({} sinon)"),
    ("state", "any | null", True, "ce que votre réponse précédente a mis dans « state » ; null au premier appel"),
]
RESPONSE_FIELDS = [
    ("laws", "array<string>", True, f"lois proposées (au plus {MAX_LAWS}) ; chaque loi est analysée, une loi invalide est ignorée et comptée"),
    ("state", "any", False, f"mémoire renvoyée telle quelle au prochain appel et sauvegardée dans les checkpoints (≤ {MAX_STATE_BYTES // 1024} Ko en JSON)"),
    ("done", "boolean", False, "true pour arrêter l'algorithme après cette itération"),
]


def json_schema():
    """Schéma JSON (draft 2020-12) de la requête et de la réponse, généré depuis les listes ci-dessus."""
    def prop(t, desc):
        base = {"description": desc}
        if t.startswith("array<{"):
            base.update(type="array", items={"type": "object", "required": ["expr", "cost"],
                                             "properties": {"expr": {"type": "string"}, "cost": {"type": "number"}}})
        elif t.startswith("array"):
            base.update(type="array", items={"type": "string"})
        elif t in ("string", "integer", "object", "boolean"):
            base["type"] = t
        return base
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": "edge-algo-1.schema.json", "title": "Protocole edge-algo/1 (Edge Control)",
        "$defs": {
            "request": {"type": "object", "required": [f for f, _, req, _ in REQUEST_FIELDS if req],
                        "properties": {f: prop(t, d) for f, t, _, d in REQUEST_FIELDS}},
            "response": {"type": "object", "required": [f for f, _, req, _ in RESPONSE_FIELDS if req],
                         "properties": {f: prop(t, d) for f, t, _, d in RESPONSE_FIELDS}},
        },
    }


class ProtocolError(RuntimeError):
    pass


def check_response(data):
    if not isinstance(data, dict):
        raise ProtocolError("La réponse doit être un objet JSON")
    laws = data.get("laws", [])
    if not isinstance(laws, list) or not all(isinstance(x, str) for x in laws):
        raise ProtocolError("« laws » doit être une liste de chaînes")
    state = data.get("state")
    if state is not None and len(json.dumps(state)) > MAX_STATE_BYTES:
        raise ProtocolError("« state » dépasse 64 Ko")
    return {"laws": laws[:MAX_LAWS], "state": state, "done": bool(data.get("done"))}


# ---------------------------------------------------------------- API HTTP
def check_url(url, allow_private):
    """Refuse les schémas non HTTP et, sauf autorisation, les adresses internes (SSRF)."""
    u = urllib.parse.urlparse(url)
    if u.scheme not in ("http", "https") or not u.hostname:
        raise ProtocolError("L'URL doit être en http:// ou https://")
    if allow_private:
        return
    try:
        infos = socket.getaddrinfo(u.hostname, u.port or (443 if u.scheme == "https" else 80))
    except socket.gaierror:
        raise ProtocolError(f"Nom d'hôte introuvable : {u.hostname}")
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
            raise ProtocolError(
                f"Adresse interne refusée ({ip}). L'administrateur peut autoriser les adresses "
                "privées avec EDGE_ALLOW_PRIVATE_ALGO_URLS=1 (usage local ou réseau de confiance).")


def call_http(url, request, token=None, timeout=10, allow_private=False):
    check_url(url, allow_private)
    headers = {"content-type": "application/json", "user-agent": "edge-control/edge-algo-1"}
    if token:
        headers["authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, data=json.dumps(request).encode(), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read(MAX_RESPONSE_BYTES + 1)
    except urllib.error.HTTPError as e:
        raise ProtocolError(f"HTTP {e.code} : {e.read(300).decode(errors='replace')}")
    except (urllib.error.URLError, socket.timeout, TimeoutError) as e:
        raise ProtocolError(f"Appel impossible : {getattr(e, 'reason', e)}")
    if len(body) > MAX_RESPONSE_BYTES:
        raise ProtocolError("Réponse trop volumineuse (> 256 Ko)")
    try:
        return check_response(json.loads(body.decode()))
    except ValueError:
        raise ProtocolError("La réponse n'est pas du JSON")


# ---------------------------------------------------------------- script Python
SANDBOX = os.path.join(os.path.dirname(__file__), "sandbox_runner.py")


def _limits(cpu_s, mem_mb):
    def apply():
        try:
            import resource
            resource.setrlimit(resource.RLIMIT_CPU, (cpu_s, cpu_s))
            resource.setrlimit(resource.RLIMIT_AS, (mem_mb << 20, mem_mb << 20))
            resource.setrlimit(resource.RLIMIT_FSIZE, (1 << 20, 1 << 20))
            os.setsid()
        except Exception:  # noqa: BLE001 — plateformes sans `resource`
            pass
    return apply


def call_python(code, request, timeout=10, mem_mb=512):
    """Exécute `propose(request)` du script dans un sous-processus isolé (python -I, limites)."""
    with tempfile.TemporaryDirectory(prefix="edge-algo-") as tmp:
        path = os.path.join(tmp, "plugin.py")
        with open(path, "w") as f:
            f.write(code)
        try:
            proc = subprocess.run(
                [sys.executable, "-I", SANDBOX, path], input=json.dumps(request).encode(),
                capture_output=True, timeout=timeout, cwd=tmp, env={"PATH": "/usr/bin:/bin", "HOME": tmp},
                preexec_fn=_limits(timeout, mem_mb) if os.name == "posix" else None,
            )
        except subprocess.TimeoutExpired:
            raise ProtocolError(f"Le script a dépassé {timeout} s")
    if proc.returncode != 0:
        err = proc.stderr.decode(errors="replace").strip().splitlines()
        raise ProtocolError("Erreur du script : " + (err[-1] if err else f"code {proc.returncode}"))
    out = proc.stdout[: MAX_RESPONSE_BYTES + 1]
    try:
        return check_response(json.loads(out.decode()))
    except ValueError:
        raise ProtocolError("Le script doit afficher un seul objet JSON")
