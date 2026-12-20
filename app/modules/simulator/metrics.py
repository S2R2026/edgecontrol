"""Indicateurs de performance d'une réponse (registre extensible)."""
from app.core.registry import Registry

METRICS = Registry("indicateur")
#: sources d'indicateurs définis par les utilisateurs : préfixe → objet avec
#:   compute(ident, out, sc, dt) -> float | None   (out = résultat de run_scenario, sc = scénario)
#:   describe(owner_id) -> {"user:3": {label, unit, better}}
EXTRA = Registry("source d'indicateurs")


def metric(name, label, unit=""):
    def deco(fn):
        fn.label, fn.unit = label, unit
        METRICS.register(name, fn)
        return fn
    return deco


@metric("iae", "IAE ∫|e|dt")
def iae(y, r, s, dt):
    return sum(abs(a - b) for a, b in zip(r, y)) * dt


@metric("ise", "ISE ∫e²dt")
def ise(y, r, s, dt):
    return sum((a - b) ** 2 for a, b in zip(r, y)) * dt


@metric("overshoot", "Dépassement", "%")
def overshoot(y, r, s, dt):
    ref = r[0] if r else 0
    first = [i for i in range(len(r)) if r[i] == ref]
    seg = [y[i] for i in first]
    if not seg or abs(ref) < 1e-9:
        return 0.0
    peak = max(seg) if ref > 0 else min(seg)
    return max(0.0, (peak - ref) / abs(ref) * 100)


@metric("rise_time", "Temps de montée 10–90 %", "s")
def rise_time(y, r, s, dt):
    ref = r[0] if r else 0
    y0 = y[0] if y else 0
    span = ref - y0
    if abs(span) < 1e-9:
        return None
    t10 = next((i for i, v in enumerate(y) if (v - y0) / span >= 0.1), None)
    t90 = next((i for i, v in enumerate(y) if (v - y0) / span >= 0.9), None)
    return (t90 - t10) * dt if t10 is not None and t90 is not None else None


@metric("settling", "Temps de réponse à 2 %", "s")
def settling(y, r, s, dt):
    if not y:
        return None
    for i in range(len(y) - 1, -1, -1):
        if abs(y[i] - r[i]) > 0.02 * max(abs(r[i]), 1e-6):
            return (i + 1) * dt if i + 1 < len(y) else None
    return 0.0


@metric("steady_error", "Erreur finale |e|")
def steady_error(y, r, s, dt):
    n = max(len(y) // 10, 1)
    return sum(abs(a - b) for a, b in zip(r[-n:], y[-n:])) / n if y else None


@metric("energy", "Énergie de commande ∫σ²dt")
def energy(y, r, s, dt):
    return sum(v * v for v in s) * dt


@metric("peak_sigma", "|σ| max")
def peak_sigma(y, r, s, dt):
    return max((abs(v) for v in s), default=0.0)


def compute(y, r, s, dt, diverged=False):
    if diverged:
        return {name: None for name in METRICS.names()}
    out = {}
    for name, fn in METRICS.items():
        v = fn(y, r, s, dt)
        out[name] = round(v, 5) if isinstance(v, float) else v
    return out


def describe(owner_id=None):
    """Indicateurs intégrés (+ ceux de l'utilisateur si owner_id). `better` : lower (défaut) ou higher."""
    info = {name: {"label": fn.label, "unit": fn.unit, "better": "lower"} for name, fn in METRICS.items()}
    if owner_id is not None:
        for _, src in EXTRA.items():
            try:
                info.update(src.describe(owner_id))
            except Exception:  # noqa: BLE001
                pass
    return info


def compute_extra(names, out, sc, dt):
    """Valeurs des indicateurs « préfixe:ident » demandés (None si incalculable)."""
    res = {}
    for name in names:
        if ":" not in str(name):
            continue
        prefix, _, ident = name.partition(":")
        try:
            v = None if out.get("diverged") else EXTRA.get(prefix).compute(ident, out, sc, dt)
        except Exception:  # noqa: BLE001 — formule supprimée ou invalide : pas de valeur
            v = None
        res[name] = round(v, 6) if isinstance(v, float) and v == v else None
    return res
