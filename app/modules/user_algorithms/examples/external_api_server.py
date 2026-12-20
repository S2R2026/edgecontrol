"""Exemple d'API externe compatible edge-algo/1 (bibliothèque standard uniquement).

Lancement :   python external_api_server.py            → http://127.0.0.1:8765/propose
Puis, dans Edge Control : Mes algorithmes → API externe → URL http://127.0.0.1:8765/propose
(l'administrateur doit autoriser les adresses locales : EDGE_ALLOW_PRIVATE_ALGO_URLS=1).

Stratégie : recherche locale sur les gains d'un PID. Au premier appel, propose une grille ;
ensuite, perturbe les gains de la meilleure loi reçue dans `history`. L'état `state`
mémorise l'amplitude de perturbation, réduite quand aucune amélioration n'apparaît.
Remplacez la fonction propose() par votre propre algorithme.
"""
import json
import random
import re
from http.server import BaseHTTPRequestHandler, HTTPServer

TOKEN = None          # ex. "mon-jeton" pour exiger l'en-tête Authorization: Bearer mon-jeton


def gains(expr):
    """Extrait (kp, ki, kd) d'une loi « a*e + b*ie + c*de » (0 si absent)."""
    out = []
    for var in ("e", "ie", "de"):
        m = re.search(r"\(?(-?[\d.eE+-]+)\)?\s*\*\s*" + var + r"\b", expr)
        out.append(float(m.group(1)) if m else 0.0)
    return out


def propose(req):
    rng = random.Random(req["iteration"])
    state = req.get("state") or {"scale": 1.0, "best": None}
    hist = req.get("history", [])
    if not hist or req["iteration"] == 0:
        laws = [f"{kp}*e + {ki}*ie + {kd}*de" for kp in (2, 5, 10) for ki in (0.5, 2) for kd in (0.5, 2)]
        return {"laws": laws[: req["n"]], "state": state}
    best = hist[0]
    if state["best"] is not None and best["cost"] >= state["best"] - 1e-9:
        state["scale"] = max(state["scale"] * 0.7, 0.05)          # pas d'amélioration : on resserre
    state["best"] = best["cost"]
    kp, ki, kd = gains(best["expr"])
    laws = []
    for _ in range(req["n"]):
        s = state["scale"]
        laws.append(f"{max(kp + rng.gauss(0, s * 2), 0):.4g}*e + {max(ki + rng.gauss(0, s), 0):.4g}*ie"
                    f" + {max(kd + rng.gauss(0, s), 0):.4g}*de")
    return {"laws": laws, "state": state, "done": state["scale"] <= 0.05}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        if TOKEN and self.headers.get("authorization") != f"Bearer {TOKEN}":
            self.send_response(401)
            self.end_headers()
            return
        req = json.loads(self.rfile.read(int(self.headers["content-length"])))
        body = json.dumps(propose(req)).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("edge-algo/1 sur http://127.0.0.1:8765/propose")
    HTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
