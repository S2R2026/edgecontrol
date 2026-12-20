"""θ(α, σ) = θα + ε·θσ — coûts séparables état / actionnement (équation 3).

- θα : performance de l'état (écart entre la sortie α0 et la référence ϑ) ;
- θσ : coût de l'actionnement ;
- ε  : pénalisation (ε grand → priorité à l'économie d'actionnement,
       ε petit → priorité au suivi de la référence).

POINT D'EXTENSION :

    @COST_FUNCTIONS.register("mon_critere")
    def mon_critere(alphas, sigmas, reference, dt):
        return theta_alpha, theta_sigma
"""
import math

from app.core.registry import Registry

COST_FUNCTIONS = Registry("fonction de coût")
#: sources dynamiques (formules d'utilisateurs) : préfixe → objet avec resolve(ident, owner_id) et list(owner_id)
COST_RESOLVERS = Registry("source de fonctions de coût")
DIVERGENCE_PENALTY = 1e6


@COST_FUNCTIONS.register("quadratic")
def quadratic(alphas, sigmas, reference, dt):
    """Erreur quadratique moyenne + énergie moyenne de commande."""
    n = max(len(alphas), 1)
    th_a = sum((a[0] - reference) ** 2 for a in alphas) / n
    th_s = sum(s * s for s in sigmas) / n
    return th_a, th_s


@COST_FUNCTIONS.register("absolute")
def absolute(alphas, sigmas, reference, dt):
    """Erreur absolue moyenne (IAE normalisée) + |σ| moyen."""
    n = max(len(alphas), 1)
    return sum(abs(a[0] - reference) for a in alphas) / n, sum(abs(s) for s in sigmas) / n


@COST_FUNCTIONS.register("itae")
def itae(alphas, sigmas, reference, dt):
    """Erreur absolue pondérée par le temps : pénalise les erreurs persistantes."""
    n = max(len(alphas), 1)
    T = n * dt
    th_a = sum((k * dt) * abs(a[0] - reference) for k, a in enumerate(alphas)) * dt / max(T * T / 2, 1e-9)
    return th_a, sum(s * s for s in sigmas) / n


def get_cost(name, owner_id=None):
    """Fonction de coût intégrée (« quadratic ») ou formule d'utilisateur (« user:3 »).

    owner_id : si fourni, refuse (PermissionError) la formule d'un autre utilisateur.
    """
    if ":" in str(name):
        prefix, _, ident = str(name).partition(":")
        return COST_RESOLVERS.get(prefix).resolve(ident, owner_id)
    return COST_FUNCTIONS.get(name)


def available_costs(owner_id=None):
    """[(nom, libellé)] : fonctions intégrées puis formules de l'utilisateur."""
    out = [(n, (f.__doc__ or n).strip().splitlines()[0]) for n, f in COST_FUNCTIONS.items()]
    for _, src in COST_RESOLVERS.items():
        try:
            out += src.list(owner_id)
        except Exception:  # noqa: BLE001
            pass
    return out


def evaluate_cost(name, alphas, sigmas, reference, epsilon, dt=0.05):
    """Retourne (θ, θα, θσ). Une trajectoire divergente reçoit une pénalité."""
    th_a, th_s = get_cost(name)(alphas, sigmas, reference, dt)
    theta = th_a + epsilon * th_s
    if not math.isfinite(theta) or theta > DIVERGENCE_PENALTY:
        return DIVERGENCE_PENALTY, th_a, th_s
    return theta, th_a, th_s
