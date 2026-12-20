"""Modèle analytique du checkpointing (section 4.2).

Notations du papier :
    lg   longueur de la tâche de commande, φ(lg) = lg / mips son temps d'exécution
    K    nombre de checkpoints,  φk  instant du k-ième checkpoint
    φc   coût d'une sauvegarde
    η    taux de panne (MTBF X = 1/η, pannes i.i.d. exponentielles)
    p    probabilité qu'un rollback réussisse ; 1 − p → redémarrage
    ε    durée d'un rollback (noté rollback_cost ici pour éviter la confusion avec l'ε de l'éq. 3)
    δ    durée d'un redémarrage de la tâche (restart_cost)

Interprétation retenue des équations (dont la mise en forme est altérée dans le texte source) :
    (9)  I_k = φ_{k+1} − φ_k − φc
    (10) H = Σ_{k=0}^{K-1} h3·h4 ,  h3 = e^{η ρ*} − 1 ,  h4 = 1/η + p·ε + (1−p)·δ ,  ρ* = I* + φc
         (temps attendu pour terminer K segments de travail I* suivis d'une sauvegarde,
          sous pannes exponentielles avec récupération de coût moyen p·ε + (1−p)·δ)
    (11) intervalle optimal — approximation de Young : I* = √(2·φc·X) ;
         on fournit aussi la recherche numérique du K qui minimise H.
"""
import math


def checkpoint_interval(phi_k, phi_k1, phi_c):
    """Équation (9)."""
    return phi_k1 - phi_k - phi_c


def recovery_cost(p, rollback_cost, restart_cost):
    return p * rollback_cost + (1 - p) * restart_cost


def expected_segment_time(interval, eta, phi_c, p, rollback_cost, restart_cost):
    """h3·h4 : temps attendu pour un segment (travail I + sauvegarde φc)."""
    if eta <= 0:
        return interval + phi_c
    rho = interval + phi_c
    h3 = math.expm1(eta * rho)
    h4 = 1.0 / eta + recovery_cost(p, rollback_cost, restart_cost)
    return h3 * h4


def expected_completion_time(work, k, eta, phi_c, p, rollback_cost, restart_cost):
    """Équation (10) : H pour une tâche de durée `work` découpée en K segments égaux."""
    if k < 1:
        raise ValueError("K ≥ 1")
    interval = work / k
    return k * expected_segment_time(interval, eta, phi_c, p, rollback_cost, restart_cost)


def optimal_interval(mtbf, phi_c):
    """Équation (11) — Young : I* = √(2·φc·X)."""
    if mtbf <= 0 or phi_c <= 0:
        return float("inf")
    return math.sqrt(2.0 * phi_c * mtbf)


def optimal_k(work, eta, phi_c, p, rollback_cost, restart_cost, k_max=500):
    """K qui minimise H (recherche exhaustive, H est unimodal en K)."""
    best_k, best_h = 1, float("inf")
    for k in range(1, k_max + 1):
        h = expected_completion_time(work, k, eta, phi_c, p, rollback_cost, restart_cost)
        if h < best_h:
            best_k, best_h = k, h
        elif h > best_h * 1.5:
            break
    return best_k, best_h


def expected_time_without_checkpoint(work, eta, restart_cost):
    """Temps attendu SANS checkpoint : chaque panne relance la tâche depuis le début.

    H0 = (e^{η·w} − 1)·(1/η + δ)  (pannes exponentielles, aucune sauvegarde, aucune sauvegarde finale).
    Sert d'option « K = 0 » : le modèle (10) ne peut pas la représenter, car il compte φc par segment.
    """
    if eta <= 0:
        return work
    return math.expm1(eta * work) * (1.0 / eta + restart_cost)


def best_strategy(work, eta, phi_c, p, rollback_cost, restart_cost, k_max=500):
    """Choisit entre « pas de checkpoint » (K = 0) et le meilleur K ≥ 1 de l'équation (10).

    Retourne (K, H) avec K = 0 si ne pas checkpointer est préférable selon le modèle.
    """
    k, h = optimal_k(work, eta, phi_c, p, rollback_cost, restart_cost, k_max)
    h0 = expected_time_without_checkpoint(work, eta, restart_cost)
    return (0, h0) if h0 <= h else (k, h)


def should_checkpoint(remaining_work, phi_c, unit=1.0):
    """Ne sauvegarder que si le travail restant dépasse le coût de sauvegarde
    (et au moins une unité de temps) : sinon la tâche finit avant que la sauvegarde ne serve."""
    return remaining_work > max(phi_c, unit)


def h_curve(work, eta, phi_c, p, rollback_cost, restart_cost, k_max=60):
    return [
        {"k": k, "H": expected_completion_time(work, k, eta, phi_c, p, rollback_cost, restart_cost)}
        for k in range(1, k_max + 1)
    ]
