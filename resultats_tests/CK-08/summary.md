# CK-08 — Pannes non exponentielles (Weibull)

- **Domaine / cas** : Article — checkpointing (tâche générique) / pannes
- **But** : Vérifier que le checkpoint reste rentable quand les pannes ne suivent pas la loi exponentielle supposée par Young (pannes groupées ou d'usure, même MTBF).
- **Mesures** : temps moyen et gain pour une forme k de 0,5 à 3
- **Origine** : nouveau
- **Profil** : complet · durée 5.9 s · 2026-12-12T07:30:38
- **Verdict** : OK

**Résultat clé** : gain Young selon la forme des pannes (même MTBF de 20 s) : k=0.5 → 31.1 % ; k=1.0 → 44.1 % ; k=3.0 → 82.6 %

Loi de Weibull de même moyenne (MTBF = 1/η = 20 s). k = 1 : exponentielle (hypothèse de Young) ; k < 1 : pannes groupées ; k > 1 : pannes d'usure, plus régulières.

| Forme k | Stratégie | Temps ± IC95 (s) | Gain (%) | Pannes | Travail perdu (s) |
|---|---|---|---|---|---|
| 0.5 | aucun | 66.42 ± 2.60 | — | 4.51 | 27.40 |
| 0.5 | young | 45.76 ± 0.97 | 31.1 ± 3.8 | 3.53 | 8.54 |
| 0.5 | K* | 45.76 ± 0.97 | 31.1 ± 3.8 | 3.53 | 8.54 |
| 0.7 | aucun | 68.59 ± 2.70 | — | 3.65 | 31.29 |
| 0.7 | young | 44.02 ± 0.89 | 35.8 ± 3.9 | 2.68 | 8.11 |
| 0.7 | K* | 44.02 ± 0.89 | 35.8 ± 3.9 | 2.68 | 8.11 |
| 1.0 | aucun | 75.82 ± 3.23 | — | 3.42 | 38.98 |
| 1.0 | young | 42.37 ± 0.78 | 44.1 ± 4.3 | 2.07 | 7.27 |
| 1.0 | K* | 42.37 ± 0.78 | 44.1 ± 4.3 | 2.07 | 7.27 |
| 1.5 | aucun | 90.84 ± 4.12 | — | 3.69 | 53.47 |
| 1.5 | young | 41.21 ± 0.71 | 54.6 ± 4.6 | 1.71 | 6.64 |
| 1.5 | K* | 41.21 ± 0.71 | 54.6 ± 4.6 | 1.71 | 6.64 |
| 2.0 | aucun | 115.60 ± 5.62 | — | 4.64 | 76.32 |
| 2.0 | young | 40.39 ± 0.62 | 65.1 ± 4.9 | 1.55 | 6.05 |
| 2.0 | K* | 40.39 ± 0.62 | 65.1 ± 4.9 | 1.55 | 6.05 |
| 3.0 | aucun | 230.99 ± 13.88 | — | 9.69 | 181.61 |
| 3.0 | young | 40.24 ± 0.63 | 82.6 ± 6.1 | 1.49 | 5.99 |
| 3.0 | K* | 40.24 ± 0.63 | 82.6 ± 6.1 | 1.49 | 5.99 |

## Graphiques

![balayage.png](balayage.png)
