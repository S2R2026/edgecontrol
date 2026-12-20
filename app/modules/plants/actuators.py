"""Actionneurs : ce qui se passe entre la commande σ calculée par la CVM et l'entrée réelle du plant.

Chaque plant possède une **chaîne** d'actionneurs (liste ordonnée, éventuellement vide = actionneur idéal) :

    commande σ ─► [retard réseau de l'edge] ─► actionneur 1 ─► actionneur 2 ─► … ─► entrée du plant

Un actionneur est un filtre à état, recréé à chaque simulation :

    class MonActionneur(Actuator):
        label = "…"
        params = {"nom": (défaut, min, max, "aide")}
        def apply(self, u, dt): ...   # renvoie la sortie à ce pas

POINT D'EXTENSION : @ACTUATORS.register("nom"), ou une formule « actionneur » du module formulas
(résolue par ACT_RESOLVERS sous le nom « user:<id> »).
"""
import math
from collections import deque

from app.core.registry import Registry

ACTUATORS = Registry("actionneur")
#: sources dynamiques (formules d'utilisateurs) : préfixe → objet avec resolve(ident, owner_id) et list(owner_id)
ACT_RESOLVERS = Registry("source d'actionneurs")
MAX_CHAIN = 6


class Actuator:
    label = ""
    description = ""
    params = {}

    def __init__(self, **kw):
        self.p = {k: float(kw.get(k, v[0])) for k, v in self.params.items()}
        self.y = 0.0
        self.t = 0.0

    def __call__(self, u, dt):
        self.y = float(self.apply(u, dt))
        if not math.isfinite(self.y):
            self.y = 0.0
        self.t += dt
        return self.y

    def apply(self, u, dt):
        raise NotImplementedError


@ACTUATORS.register("saturation")
class Saturation(Actuator):
    label = "Saturation"
    description = "Limite l'amplitude : |sortie| ≤ limite."
    params = {"limit": (5.0, 0.001, 1e6, "amplitude maximale")}

    def apply(self, u, dt):
        return max(-self.p["limit"], min(self.p["limit"], u))


@ACTUATORS.register("rate_limit")
class RateLimit(Actuator):
    label = "Limiteur de vitesse"
    description = "La sortie ne peut pas varier de plus de `rate` unités par seconde (vanne, vérin)."
    params = {"rate": (10.0, 0.001, 1e6, "variation maximale par seconde")}

    def apply(self, u, dt):
        step = self.p["rate"] * dt
        return self.y + max(-step, min(step, u - self.y))


@ACTUATORS.register("lag")
class FirstOrderLag(Actuator):
    label = "Retard du premier ordre"
    description = "Moteur ou chauffe : la sortie rejoint la commande avec une constante de temps τ."
    params = {"tau": (0.2, 0.001, 1e3, "constante de temps τ (s)")}

    def apply(self, u, dt):
        return self.y + min(1.0, dt / self.p["tau"]) * (u - self.y)


@ACTUATORS.register("deadzone")
class DeadZone(Actuator):
    label = "Zone morte"
    description = "Aucune action tant que |commande| < largeur (frottement sec, jeu mécanique)."
    params = {"width": (0.2, 0.0, 1e3, "demi-largeur de la zone morte")}

    def apply(self, u, dt):
        w = self.p["width"]
        return 0.0 if abs(u) < w else u - math.copysign(w, u)


@ACTUATORS.register("quantizer")
class Quantizer(Actuator):
    label = "Quantification"
    description = "Sortie arrondie au pas le plus proche (convertisseur numérique-analogique, moteur pas à pas)."
    params = {"step": (0.1, 1e-6, 1e3, "pas de quantification")}

    def apply(self, u, dt):
        return round(u / self.p["step"]) * self.p["step"]


@ACTUATORS.register("delay")
class TransportDelay(Actuator):
    label = "Retard pur"
    description = "La commande arrive après `seconds` secondes (transport, bus de terrain)."
    params = {"seconds": (0.1, 0.0, 60.0, "retard (s)")}

    def apply(self, u, dt):
        if not hasattr(self, "_q"):
            self._q = deque([0.0] * int(round(self.p["seconds"] / dt)))
        self._q.append(u)
        return self._q.popleft()


# ---------------------------------------------------------------- chaînes
def get_class(name, owner_id=None):
    if ":" in str(name):
        prefix, _, ident = str(name).partition(":")
        return ACT_RESOLVERS.get(prefix).resolve(ident, owner_id)
    return ACTUATORS.get(name)


def available(owner_id=None):
    """[(nom, classe)] : actionneurs intégrés puis ceux de l'utilisateur."""
    out = list(ACTUATORS.items())
    for _, src in ACT_RESOLVERS.items():
        try:
            out += src.list(owner_id)
        except Exception:  # noqa: BLE001
            pass
    return out


def describe(owner_id=None):
    return {n: {"label": c.label, "description": c.description,
                "params": {k: {"default": v[0], "min": v[1], "max": v[2], "help": v[3]} for k, v in c.params.items()}}
            for n, c in available(owner_id)}


def validate_chain(spec, owner_id=None):
    """Nettoie une chaîne [{type, params}] : types connus et autorisés, paramètres bornés."""
    if not isinstance(spec, list):
        raise ValueError("La chaîne d'actionneurs doit être une liste")
    if len(spec) > MAX_CHAIN:
        raise ValueError(f"{MAX_CHAIN} actionneurs au maximum")
    out = []
    for item in spec:
        name = str(item.get("type", ""))
        try:
            cls = get_class(name, owner_id)
        except (KeyError, PermissionError, ValueError):
            raise ValueError(f"Actionneur inconnu ou non autorisé : {name}")
        params = {}
        for k, (d, lo, hi, _) in cls.params.items():
            raw = (item.get("params") or {}).get(k, d)
            try:
                v = float(raw)
            except (TypeError, ValueError):
                raise ValueError(f"{cls.label} : {k} doit être un nombre")
            params[k] = min(max(v, lo), hi)
        out.append({"type": name, "params": params})
    return out


def make_chain(spec):
    """Instances neuves (état remis à zéro) pour une simulation."""
    return [get_class(a["type"])(**a.get("params", {})) for a in (spec or [])]


def chain_label(spec):
    if not spec:
        return "idéal"
    parts = []
    for a in spec:
        try:
            parts.append(get_class(a["type"]).label)
        except Exception:  # noqa: BLE001
            parts.append(a["type"])
    return " → ".join(parts)
