"""Dynamiques des plants : dα/dt = f(α, σ) (équation 2), intégrées par Euler.

α ∈ R^Mα est l'état mesuré par les capteurs, σ ∈ R l'entrée d'actionnement.

POINT D'EXTENSION — ajouter un type de plant :

    @DYNAMICS.register("mon_plant")
    class MonPlant(Dynamics):
        label = "..."
        state_dim = 2
        defaults = {"k": 1.0}
        def derivative(self, a, sigma): return [a[1], -self.p["k"]*a[0] + sigma]
"""
import math
import random

from app.core.registry import Registry

DYNAMICS = Registry("dynamique")
#: sources dynamiques (formules d'utilisateurs) : préfixe → objet avec resolve(ident, owner_id) et list(owner_id)
DYN_RESOLVERS = Registry("source de dynamiques")
SIGMA_LIMIT = 50.0  # saturation des actionneurs


class Dynamics:
    label = ""
    description = ""
    state_dim = 1
    defaults = {}
    initial_state = None

    def __init__(self, params=None):
        self.p = {**self.defaults, **(params or {})}

    def x0(self):
        return list(self.initial_state or [0.0] * self.state_dim)

    def derivative(self, a, sigma):
        raise NotImplementedError

    def constrain(self, a):
        return a

    #: type de rendu dans le simulateur visuel (tank, cart, heater, beam, gauge)
    visual = "gauge"
    #: noms des composantes d'état pour l'affichage
    state_labels = ("α0",)
    #: chaîne d'actionneurs [{type, params}] et retard réseau (pas), fixés par plants.services.build_dynamics
    actuator_spec = ()
    delay_steps = 0

    # ---- simulation de la boucle fermée (figure 2) -------------------------
    def simulate(self, law, reference, steps, dt, noise=0.0, rng=None, record=False):
        """Exécute la boucle capteurs → CVM (loi) → actionneurs sur K pas.

        `law` est une fonction env -> σ (arbre compilé). Retourne (alphas, sigmas).
        Le bruit de mesure explique qu'une ré-évaluation ne donne pas toujours le même θ.
        """
        out = self.run_scenario(law, steps, dt, reference=reference, noise=noise, rng=rng)
        return out["alpha"], out["sigma"]

    def run_scenario(self, law, steps, dt, reference=1.0, ref_steps=(), disturbances=(), failures=(),
                     fail_mode="hold", noise=0.0, rng=None, sigma_limit=SIGMA_LIMIT, deriv_filter=0.0):
        """Boucle fermée avec un scénario (utilisée par le simulateur visuel).

        - ref_steps    : [(t, valeur)] — changements de la référence ϑ
        - disturbances : [(t, amplitude)] — choc ajouté à l'état α0 à l'instant t
        - failures     : [(t_début, durée)] — panne de CVM : pendant la fenêtre, la commande
                         n'est plus calculée (fail_mode 'hold' = dernière σ, 'zero' = σ = 0)
        L'environnement de la loi contient e = ϑ − α0, ie = ∫e dt, de = de/dt et a0..aN.
        deriv_filter > 0 filtre de/dt (passe-bas du 1er ordre, constante de temps en s) ; 0 = dérivée brute.

        Entre la commande σ et le plant : le retard réseau de l'edge (`delay_steps`, aller-retour),
        puis la chaîne d'actionneurs (`actuator_spec`). `sigma` reste la commande calculée par la
        CVM ; `sigma_applied` est ce que le plant reçoit réellement.
        """
        from collections import deque
        from .actuators import make_chain
        chain = make_chain(self.actuator_spec)
        pipe = deque([0.0] * int(self.delay_steps)) if self.delay_steps else None
        applied_log = []
        rng = rng or random.Random(0)
        a = self.x0()
        ref_steps = sorted(ref_steps)
        dist = {int(round(t / dt)): amp for t, amp in disturbances}
        fail_ks = {k for t0, d in failures for k in range(int(round(t0 / dt)), int(round((t0 + d) / dt)))}
        alphas, sigmas, refs, errors, failed = [], [], [], [], []
        ie, e_prev, s = 0.0, None, 0.0
        de_f = 0.0  # dérivée filtrée (si deriv_filter > 0)
        for k in range(steps):
            t = k * dt
            ref = reference
            for ts, v in ref_steps:
                if t >= ts:
                    ref = v
            if k in dist:
                a = self.constrain([a[0] + dist[k]] + a[1:])
            measured = [x + rng.gauss(0, noise) if noise else x for x in a]
            e = ref - measured[0]
            ie = max(-100.0, min(100.0, ie + e * dt))
            de_raw = 0.0 if e_prev is None else (e - e_prev) / dt
            if deriv_filter > 0:  # filtre passe-bas du 1er ordre (constante de temps deriv_filter, en s)
                de_f += dt / (deriv_filter + dt) * (de_raw - de_f)
                de = de_f
            else:
                de = de_raw
            e_prev = e
            down = k in fail_ks
            if down:
                s = s if fail_mode == "hold" else 0.0
            else:
                env = {f"a{i}": v for i, v in enumerate(measured)}
                env.update(e=e, ie=ie, de=de)
                try:
                    s = float(law(env))
                except (OverflowError, ValueError, ZeroDivisionError):
                    s = 0.0
                if not math.isfinite(s):
                    s = 0.0
                s = max(-sigma_limit, min(sigma_limit, s))
            u = s
            if pipe is not None:
                pipe.append(u)
                u = pipe.popleft()
            for act in chain:
                u = act(u, dt)
            applied_log.append(u)
            d = self.derivative(a, u)
            a = self.constrain([x + dt * dx for x, dx in zip(a, d)])
            if any(not math.isfinite(x) or abs(x) > 1e6 for x in a):
                alphas.append([1e6] * self.state_dim)
                sigmas.append(s)
                refs.append(ref)
                errors.append(1e6)
                failed.append(down)
                break
            alphas.append(list(a))
            sigmas.append(s)
            refs.append(ref)
            errors.append(ref - a[0])
            failed.append(down)
        return {"alpha": alphas, "sigma": sigmas, "sigma_applied": applied_log[:len(sigmas)],
                "ref": refs, "error": errors, "cvm_down": failed,
                "diverged": len(alphas) < steps or (alphas and alphas[-1][0] >= 1e6)}


@DYNAMICS.register("first_order")
class FirstOrder(Dynamics):
    label = "Premier ordre (four, moteur)"
    description = "τ·dα/dt = −α + K·σ"
    defaults = {"tau": 1.0, "gain": 2.0}
    visual = "heater"
    state_labels = ("température",)

    def derivative(self, a, s):
        return [(-a[0] + self.p["gain"] * s) / self.p["tau"]]


@DYNAMICS.register("unstable")
class Unstable(Dynamics):
    label = "Instable du 1er ordre"
    description = "dα/dt = a·α + b·σ  (a > 0 : diverge sans commande)"
    defaults = {"a": 0.8, "b": 1.0}
    initial_state = [0.5]
    visual = "beam"
    state_labels = ("position de la bille",)

    def derivative(self, a, s):
        return [self.p["a"] * a[0] + self.p["b"] * s]


@DYNAMICS.register("mass_spring")
class MassSpringDamper(Dynamics):
    label = "Masse-ressort-amortisseur (bras robotisé)"
    description = "α0 = position, α1 = vitesse ; m·α1' = −k·α0 − c·α1 + σ"
    state_dim = 2
    defaults = {"m": 1.0, "k": 2.0, "c": 0.3}
    visual = "cart"
    state_labels = ("position", "vitesse")

    def derivative(self, a, s):
        return [a[1], (-self.p["k"] * a[0] - self.p["c"] * a[1] + s) / self.p["m"]]


@DYNAMICS.register("tank")
class Tank(Dynamics):
    label = "Réservoir (procédé non linéaire)"
    description = "A·dh/dt = σ − c·√h ,  h ≥ 0"
    defaults = {"area": 1.0, "c": 0.5}
    visual = "tank"
    state_labels = ("niveau h",)

    def derivative(self, a, s):
        return [(s - self.p["c"] * math.sqrt(max(a[0], 0.0))) / self.p["area"]]

    def constrain(self, a):
        return [max(a[0], 0.0)]


@DYNAMICS.register("dc_motor")
class DCMotor(Dynamics):
    label = "Moteur à courant continu"
    description = "α0 = vitesse ω, α1 = courant i ; J·ω' = K·i − b·ω ; L·i' = −R·i − K·ω + σ (tension)"
    state_dim = 2
    defaults = {"J": 0.05, "b": 0.1, "K": 0.5, "R": 1.0, "L": 0.5}
    visual = "gauge"
    state_labels = ("vitesse ω", "courant i")

    def derivative(self, a, s):
        p = self.p
        return [(p["K"] * a[1] - p["b"] * a[0]) / p["J"], (-p["R"] * a[1] - p["K"] * a[0] + s) / p["L"]]


@DYNAMICS.register("pendulum")
class InvertedPendulum(Dynamics):
    label = "Pendule inversé"
    description = "α0 = angle θ, α1 = vitesse ; θ'' = (g/l)·sin θ − c·θ' + σ/(m·l²). Instable sans commande."
    state_dim = 2
    defaults = {"g": 9.81, "l": 1.0, "m": 1.0, "c": 0.5}
    initial_state = [0.2, 0.0]
    visual = "beam"
    state_labels = ("angle θ", "vitesse angulaire")

    def derivative(self, a, s):
        p = self.p
        return [a[1], p["g"] / p["l"] * math.sin(a[0]) - p["c"] * a[1] + s / (p["m"] * p["l"] ** 2)]


def get_class(name, owner_id=None):
    """Classe de dynamique : intégrée (« tank ») ou définie par formule (« user:12 »)."""
    if ":" in str(name):
        prefix, _, ident = str(name).partition(":")
        return DYN_RESOLVERS.get(prefix).resolve(ident, owner_id)
    return DYNAMICS.get(name)


def available(owner_id=None):
    """[(nom, classe)] : dynamiques intégrées puis celles de l'utilisateur."""
    out = list(DYNAMICS.items())
    for _, src in DYN_RESOLVERS.items():
        try:
            out += src.list(owner_id)
        except Exception:  # noqa: BLE001
            pass
    return out


def build(name, params=None):
    return get_class(name)(params)
