"""SDK minimal pour écrire un algorithme Edge Control (protocole edge-algo/1).

Bibliothèque standard uniquement : copiez ce fichier à côté de votre code.

    from edge_algo_sdk import EdgeAlgorithm, serve, run_local

    class MonAlgo(EdgeAlgorithm):
        def first_laws(self, req):                      # itération 0 : aucune loi évaluée
            return ["2*e + 0.5*ie", "4*e + 1*ie + 0.2*de"]

        def next_laws(self, req, history, state):       # itérations suivantes
            best = history[0]["expr"]                     # meilleure loi (coût le plus bas)
            return [best + " + 0.1*de", best + " - 0.1*de"]

    # 1) l'essayer hors ligne, sur un plant jouet (les vrais coûts viennent de la plateforme) :
    run_local(MonAlgo(), iterations=5)
    # 2) l'exposer comme API externe :
    serve(MonAlgo(), port=8765, token=None)            # POST http://hôte:8765/propose
    # 3) ou le téléverser comme « Script Python » : définissez propose = MonAlgo().handle

Contrat (voir la page « Guide du développeur » dans Edge Control) :
    requête  {protocol, action, iteration, n, variables, functions, plant, history, params, state}
    réponse  {"laws": [str, …], "state": <JSON>, "done": bool}
Une loi est une expression des variables reçues (e, ie, de, a0…) avec + - * / ( ) et
sin cos exp log tan. La plateforme simule chaque loi et calcule son coût θ ; votre
algorithme ne voit que les expressions et leurs coûts.
"""
import json
import math
import random
import re
from http.server import BaseHTTPRequestHandler, HTTPServer

PROTOCOL = "edge-algo/1"
MAX_LAWS = 50
MAX_STATE_BYTES = 64 * 1024
_LAW_RE = re.compile(r"^[\w\s.+\-*/()]+$")


class ProtocolError(ValueError):
    pass


# ---------------------------------------------------------------- algorithme
class EdgeAlgorithm:
    """Classe de base : implémentez first_laws et next_laws ; handle() fait le reste."""

    def first_laws(self, req):
        return ["1*e", "2*e + 0.5*ie", "4*e + 1*ie + 0.5*de"]

    def next_laws(self, req, history, state):
        raise NotImplementedError

    def is_done(self, req, history, state):
        return False

    def handle(self, req):
        """Traite une requête edge-algo/1 et renvoie une réponse valide."""
        if req.get("protocol") != PROTOCOL:
            raise ProtocolError(f"protocole inattendu : {req.get('protocol')!r}")
        state = req.get("state") if req.get("state") is not None else {}
        history = req.get("history") or []
        laws = self.first_laws(req) if not history else self.next_laws(req, history, state)
        resp = {"laws": [str(x) for x in laws][: min(int(req.get("n", MAX_LAWS)), MAX_LAWS)],
                "state": state, "done": bool(self.is_done(req, history, state))}
        validate_response(resp, req.get("variables"))
        return resp


# ---------------------------------------------------------------- outils
def validate_response(resp, variables=None):
    """Mêmes vérifications que la plateforme (forme, taille), plus un contrôle léger des noms."""
    if not isinstance(resp, dict):
        raise ProtocolError("la réponse doit être un objet JSON")
    laws = resp.get("laws")
    if not isinstance(laws, list) or not all(isinstance(x, str) for x in laws):
        raise ProtocolError("« laws » doit être une liste de chaînes")
    if len(laws) > MAX_LAWS:
        raise ProtocolError(f"au plus {MAX_LAWS} lois")
    if "state" in resp and len(json.dumps(resp["state"])) > MAX_STATE_BYTES:
        raise ProtocolError("« state » dépasse 64 Ko")
    allowed = set(variables or []) | {"sin", "cos", "exp", "log", "tan"}
    for law in laws:
        if not _LAW_RE.match(law):
            raise ProtocolError(f"caractère interdit dans {law!r}")
        unknown = {w for w in re.findall(r"[A-Za-z_]\w*", law)} - allowed
        if variables is not None and unknown:
            raise ProtocolError(f"noms inconnus dans {law!r} : {sorted(unknown)}")
    return True


def gains(expr, names=("e", "ie", "de")):
    """Coefficients devant chaque variable dans une loi linéaire « a*e + b*ie … » (0 si absent)."""
    out = []
    for var in names:
        m = re.search(r"(-?\(?-?[\d.]+(?:e-?\d+)?\)?)\s*\*\s*" + var + r"\b", expr)
        out.append(float(m.group(1).strip("()")) if m else 0.0)
    return out


def linear_law(coefs):
    """{"e": 2, "ie": 0.5, "a1": -1} → "2*e + 0.5*ie + (-1)*a1" (parenthèses autour des négatifs)."""
    return " + ".join(f"({v:.6g})*{k}" if v < 0 else f"{v:.6g}*{k}" for k, v in coefs.items()) or "0"


# ---------------------------------------------------------------- serveur HTTP
def serve(algo, port=8765, token=None, host="0.0.0.0"):
    """Expose l'algorithme en POST /propose (et sur toute URL). token → exige Authorization: Bearer <token>."""
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            if token and self.headers.get("authorization") != f"Bearer {token}":
                return self._send(401, {"error": "jeton invalide"})
            try:
                req = json.loads(self.rfile.read(int(self.headers.get("content-length", 0))))
                self._send(200, algo.handle(req))
            except Exception as e:  # noqa: BLE001 — renvoyé à la plateforme, qui l'affiche dans le journal
                self._send(400, {"error": str(e)})

        def _send(self, code, obj):
            body = json.dumps(obj).encode()
            self.send_response(code)
            self.send_header("content-type", "application/json")
            self.send_header("content-length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a):
            pass

    print(f"edge-algo/1 sur http://{host}:{port}/propose")
    HTTPServer((host, port), Handler).serve_forever()


# ---------------------------------------------------------------- essai hors ligne
def _toy_cost(expr, dt=0.05, steps=200, ref=1.0):
    """Coût θ approché sur un plant jouet du premier ordre (τ·y' = −y + 2σ), pour essayer sans serveur."""
    ns = {"sin": math.sin, "cos": math.cos, "tan": math.tan,
          "exp": lambda x: math.exp(min(x, 50)), "log": lambda x: math.log(abs(x) + 1e-12)}
    code = compile(expr, "<loi>", "eval")
    y = ie = 0.0
    e_prev = None
    cost = 0.0
    for _ in range(steps):
        e = ref - y
        ie += e * dt
        de = 0.0 if e_prev is None else (e - e_prev) / dt
        e_prev = e
        try:
            s = float(eval(code, {"__builtins__": {}, **ns}, {"e": e, "ie": ie, "de": de, "a0": y}))  # noqa: S307
        except Exception:  # noqa: BLE001
            return 1e6
        s = max(-50.0, min(50.0, s))
        y += dt * (-y + 2 * s)
        if not math.isfinite(y) or abs(y) > 1e6:
            return 1e6
        cost += (ref - y) ** 2 + 0.01 * s * s
    return cost / steps


def run_local(algo, iterations=5, n=6, keep=8, seed=0):
    """Rejoue la boucle de la plateforme sur le plant jouet et affiche la progression."""
    random.seed(seed)
    history, state = [], None
    for it in range(iterations):
        req = {"protocol": PROTOCOL, "action": "propose", "iteration": it, "n": n,
               "variables": ["e", "a0", "ie", "de"], "functions": ["sin", "cos", "exp", "log", "tan"],
               "plant": {"dynamics": "jouet du premier ordre", "reference": 1.0}, "history": history[:keep],
               "params": {}, "state": state}
        resp = algo.handle(req)
        state = resp.get("state")
        scored = [{"expr": law, "cost": round(_toy_cost(law), 6)} for law in resp["laws"]]
        history = sorted(history + scored, key=lambda h: h["cost"])[:keep]
        print(f"itération {it} : {len(resp['laws'])} lois, meilleur θ = {history[0]['cost']:.5f}  ({history[0]['expr']})")
        if resp.get("done"):
            print("arrêt demandé par l'algorithme")
            break
    return history


if __name__ == "__main__":
    class Demo(EdgeAlgorithm):
        def next_laws(self, req, history, state):
            rng = random.Random(req["iteration"])
            kp, ki, kd = gains(history[0]["expr"])
            return [linear_law({"e": max(kp + rng.gauss(0, 1), 0), "ie": max(ki + rng.gauss(0, .3), 0),
                                "de": max(kd + rng.gauss(0, .2), 0)}) for _ in range(req["n"])]

    run_local(Demo())
