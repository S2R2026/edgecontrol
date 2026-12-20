"""Bibliothèque de formules prêtes à l'emploi (« formules existantes »).

Les lois sont utilisables directement (source « lib:<clé> ») ; toutes les entrées peuvent être
copiées dans « Mes formules » pour être modifiées. Les fonctions de coût, dynamiques,
indicateurs et actionneurs *intégrés* (écrits en Python dans leurs modules) sont listés à côté
par le module, sans être dupliqués ici.

POINT D'EXTENSION : ajouter une entrée = une ligne dans LIBRARY[type].
"""

LIBRARY = {
    "law": {
        "p": {"name": "Proportionnel", "description": "Le plus simple ; laisse souvent une erreur statique.", "raw": {"expr": "2*e"}},
        "pi": {"name": "PI", "description": "Supprime l'erreur statique.", "raw": {"expr": "3*e + 1*ie"}},
        "pid": {"name": "PID", "description": "Réglage de départ polyvalent.", "raw": {"expr": "4*e + 1*ie + 0.5*de"}},
        "pd_damped": {"name": "PI + amortissement de vitesse", "description": "Pour les plants à deux états (bras, moteur) : freine la vitesse α1.", "raw": {"expr": "6*e + 2*ie - 2*a1"}},
        "soft_sat": {"name": "Proportionnel doux", "description": "Commande bornée sans à-coup, via une fonction lisse.", "raw": {"expr": "5*sin(e/(1 + e*e))"}},
    },
    "cost": {
        "overshoot_penalty": {"name": "Suivi + pénalité de dépassement", "description": "Pénalise 10× plus fort une sortie au-dessus de la référence.",
                              "raw": {"theta_alpha": "e*e + 10*max(0, -e)**2", "theta_sigma": "s*s"}},
        "relative": {"name": "Erreur relative", "description": "Erreur rapportée à la référence : comparable d'un plant à l'autre.",
                     "raw": {"theta_alpha": "(e/(abs(ref) + 0.001))**2", "theta_sigma": "abs(s)"}},
        "time_weighted": {"name": "Erreur pondérée par le temps", "description": "Comme ITAE : les erreurs tardives coûtent plus.",
                          "raw": {"theta_alpha": "t*abs(e)", "theta_sigma": "s*s"}},
    },
    "dynamics": {
        "leaky_tank": {"name": "Réservoir à fuite linéaire", "description": "A·h' = σ − k·h, niveau positif.",
                       "raw": {"equations": "a0' = (s - k*a0)/A", "params": "A = 1\nk = 0.4", "states": "niveau",
                               "initial": "0", "bounds": "a0 >= 0", "visual": "tank"}},
        "two_tanks": {"name": "Deux réservoirs en cascade", "description": "On mesure le second réservoir, alimenté par le premier : réponse plus lente.",
                      "raw": {"equations": "a0' = s - c1*sqrt(a0)\na1' = c1*sqrt(a0) - c2*sqrt(a1)", "params": "c1 = 0.6\nc2 = 0.5",
                              "states": "niveau 2, niveau 1", "initial": "0, 0", "bounds": "a0 >= 0\na1 >= 0", "visual": "tank"}},
        "van_der_pol": {"name": "Oscillateur de Van der Pol", "description": "Oscillations auto-entretenues à stabiliser.",
                        "raw": {"equations": "a0' = a1\na1' = mu*(1 - a0*a0)*a1 - a0 + s", "params": "mu = 1",
                                "states": "position, vitesse", "initial": "0.5, 0", "bounds": "", "visual": "cart"}},
        "thermal_loss": {"name": "Four avec pertes non linéaires", "description": "Les pertes croissent avec le carré de la température.",
                         "raw": {"equations": "a0' = (g*s - k*a0 - r*a0*a0)/tau", "params": "tau = 2\ng = 2\nk = 0.5\nr = 0.1",
                                 "states": "température", "initial": "0", "bounds": "", "visual": "heater"}},
    },
    "metric": {
        "time_out_band": {"name": "Temps hors de la bande ±5 %", "description": "Durée totale passée à plus de 5 % de la référence.",
                          "raw": {"expr": "step(abs(e) - 0.05*abs(ref))", "aggregate": "integral", "window": "all", "better": "lower", "unit": "s"}},
        "in_band_ratio": {"name": "Part du temps dans la bande ±5 %", "description": "Plus haut = mieux.",
                          "raw": {"expr": "100*step(0.05*abs(ref) - abs(e))", "aggregate": "mean", "window": "all", "better": "higher", "unit": "%"}},
        "mean_effort": {"name": "Effort moyen |σ|", "description": "Usure et consommation des actionneurs.",
                        "raw": {"expr": "abs(s)", "aggregate": "mean", "window": "all", "better": "lower", "unit": ""}},
        "steady_rms": {"name": "Erreur efficace en régime établi", "description": "RMS de l'erreur sur le dernier quart.",
                       "raw": {"expr": "e", "aggregate": "rms", "window": "steady", "better": "lower", "unit": ""}},
        "failure_peak": {"name": "Écart maximal pendant les pannes", "description": "Ce que coûte une panne de CVM.",
                         "raw": {"expr": "abs(e)", "aggregate": "max", "window": "during_failure", "better": "lower", "unit": ""}},
    },
    "actuator": {
        "soft_saturation": {"name": "Saturation douce", "description": "Limite progressive (tanh) au lieu d'un écrêtage net.",
                            "raw": {"expr": "lim*tanh(u/lim)", "params": "lim = 5"}},
        "motor_gain_lag": {"name": "Moteur avec gain et inertie", "description": "Premier ordre de gain g et de constante τ.",
                           "raw": {"expr": "y + min(1, dt/tau)*(g*u - y)", "params": "tau = 0.3\ng = 1"}},
        "on_off": {"name": "Tout-ou-rien avec seuil", "description": "Relais : pleine puissance ou rien.",
                   "raw": {"expr": "level if u > threshold else (-level if u < -threshold else 0)", "params": "level = 3\nthreshold = 0.2"}},
    },
}
