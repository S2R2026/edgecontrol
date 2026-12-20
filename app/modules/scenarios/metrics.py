"""Indicateurs d'une exécution de scénario.

Les indicateurs généraux viennent du simulateur (IAE, ISE, dépassement, temps de montée…) ;
ceux-ci tiennent compte des événements du scénario (instant du choc, fenêtres de panne).
Tous sont « plus petit = meilleur ».
"""
from app.core.registry import Registry
from app.modules.simulator import metrics as sim_metrics

SCENARIO_METRICS = Registry("indicateur de scénario")


def smetric(name, label, unit=""):
    def deco(fn):
        fn.label, fn.unit = label, unit
        SCENARIO_METRICS.register(name, fn)
        return fn
    return deco


def _event_index(sc, dt):
    """Premier événement : choc, ou fin de la première panne. None s'il n'y en a pas."""
    times = [d["t"] for d in sc.get("disturbances", [])] + [f["t"] + f["duration"] for f in sc.get("failures", [])]
    return int(round(min(times) / dt)) if times else None


@smetric("recovery_time", "Temps de récupération (5 %)", "s")
def recovery_time(out, sc, dt):
    k0 = _event_index(sc, dt)
    if k0 is None:
        return None
    err, ref = out["error"], out["ref"]
    last_bad = None
    for k in range(k0, len(err)):
        if abs(err[k]) > 0.05 * max(abs(ref[k]), 0.1):
            last_bad = k
    if last_bad is None:
        return 0.0
    # si l'état ne revient jamais dans la bande, on renvoie toute la durée restante (pire cas)
    return (last_bad + 1 - k0) * dt


@smetric("peak_deviation", "Écart maximal après l'événement")
def peak_deviation(out, sc, dt):
    k0 = _event_index(sc, dt)
    if k0 is None:
        return None
    return max((abs(e) for e in out["error"][k0:]), default=None)


@smetric("iae_after", "IAE après l'événement")
def iae_after(out, sc, dt):
    k0 = _event_index(sc, dt)
    if k0 is None:
        return None
    return sum(abs(e) for e in out["error"][k0:]) * dt


@smetric("failure_drift", "Dérive pendant les pannes")
def failure_drift(out, sc, dt):
    vals = [abs(e) for e, down in zip(out["error"], out["cvm_down"]) if down]
    return max(vals) if vals else None


@smetric("chatter", "Broutement de σ (Σ|Δσ| / s)")
def chatter(out, sc, dt):
    s = out["sigma"]
    if len(s) < 2:
        return None
    return sum(abs(b - a) for a, b in zip(s, s[1:])) / (len(s) * dt)


def compute(out, sc, dt):
    """Indicateurs intégrés, indicateurs de scénario, et indicateurs d'utilisateur cités dans sc["measures"]."""
    y = [a[0] for a in out["alpha"]]
    m = sim_metrics.compute(y, out["ref"], out["sigma"], dt, out["diverged"])
    for name, fn in SCENARIO_METRICS.items():
        m[name] = None if out["diverged"] else fn(out, sc, dt)
    m.update(sim_metrics.compute_extra(sc.get("measures", []), out, sc, dt))
    return m


def describe(owner_id=None):
    info = sim_metrics.describe(owner_id)
    info.update({n: {"label": f.label, "unit": f.unit, "better": "lower"} for n, f in SCENARIO_METRICS.items()})
    if owner_id is not None:  # les indicateurs d'utilisateur à la fin
        info = {**{k: v for k, v in info.items() if ":" not in k}, **{k: v for k, v in info.items() if ":" in k}}
    return info


def event_index(sc, dt):
    """Indice du premier événement (choc ou fin de première panne), pour les indicateurs « après l'événement »."""
    return _event_index(sc, dt)
