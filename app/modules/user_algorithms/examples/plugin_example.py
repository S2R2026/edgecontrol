"""Exemple de script Python pour Edge Control (type « Script Python »).

Le script doit définir propose(request) -> dict, selon le protocole edge-algo/1 :
  request : iteration, n, variables, functions, plant, history [{expr, cost}], params, state
  retour  : {"laws": [expressions], "state": {...}, "done": False}

Il s'exécute dans un sous-processus isolé (python -I, temps CPU et mémoire limités).
Ici : un « recuit » simple sur une loi PID avec amortissement par la vitesse si elle existe.
"""
import random


def propose(request):
    rng = random.Random(1000 + request["iteration"])
    state = request.get("state") or {"temperature": 3.0}
    has_speed = "a1" in request["variables"]
    if request["history"]:
        state["temperature"] = max(state["temperature"] * 0.8, 0.1)
    t = state["temperature"]
    laws = []
    for _ in range(request["n"]):
        kp, ki, kd = rng.uniform(0, 4 * t + 2), rng.uniform(0, t + 0.5), rng.uniform(0, t)
        law = f"{kp:.3f}*e + {ki:.3f}*ie + {kd:.3f}*de"
        if has_speed:
            law += f" - {rng.uniform(0, t):.3f}*a1"
        laws.append(law)
    return {"laws": laws, "state": state, "done": t <= 0.1}
