# E-04 — Ré-optimisation sous pannes

- **Domaine / cas** : Compatibilité avec le checkpointing / pannes
- **But** : Combiner D et E : la ré-optimisation après un changement du procédé s'exécute sur une CVM qui tombe en panne ; temps jusqu'au déploiement par variante, avec et sans checkpoint.
- **Mesures** : temps jusqu'au déploiement, pannes, évaluations recalculées, gains appariés
- **Origine** : k : 2 → 4 ; η = 0,05 ; stratégies sans checkpoint / Young ; 8 configurations
- **Profil** : complet · durée 780.1 s · 2026-12-19T14:24:26
- **Verdict** : OK

**Résultat clé** : ré-optimisation sous pannes avec checkpoint : GP 14.9 s (médiane) ; plus rapides : GP-R, GP-MC

Cycle de D-04 (k : 2 → 4) exécuté sur une CVM en panne (η = 0,05 s⁻¹), sans checkpoint et avec l'intervalle de Young ; 30 runs appariés. Temps = durée de la ré-optimisation (temps CVM simulé, sauvegardes et reprises comprises).

| Configuration | Sans checkpoint (s) | Young (s) | Gain | 99ᵉ centile (s) |
|---|---|---|---|---|
| GP | 16.67 ± 3.82 | 15.46 ± 2.91 | 7.2 ± 13.1 % | 52.4 / 36.2 |
| GP-M | 37.07 ± 16.46 | 21.60 ± 4.62 | 41.7 ± 34.3 % | 231.7 / 59.5 |
| GP-R | 22.77 ± 14.19 | 16.62 ± 4.00 | 27.0 ± 50.3 % | 226.2 / 51.7 |
| GP-C | 35.47 ± 16.05 | 21.46 ± 4.10 | 39.5 ± 39.0 % | 210.9 / 44.8 |
| GP-MR | 28.98 ± 11.34 | 20.86 ± 6.21 | 28.0 ± 23.8 % | 122.2 / 92.2 |
| GP-MC | 44.43 ± 38.72 | 19.62 ± 5.22 | 55.8 ± 77.6 % | 502.8 / 63.9 |
| GP-CR | 23.02 ± 6.10 | 19.91 ± 4.15 | 13.5 ± 15.4 % | 86.4 / 57.0 |
| GP-MCR | 43.08 ± 19.88 | 27.02 ± 7.38 | 37.3 ± 38.6 % | 276.9 / 114.3 |

## Graphiques

![graphique.png](graphique.png)
