# GC-05 — GP sous pannes : taux de panne et distribution

- **Domaine / cas** : Article — GP + checkpointing / pannes
- **But** : Montrer comment le gain évolue avec η et comment le checkpoint supprime les pires cas (médiane, centiles, pire run).
- **Mesures** : temps CVM, évaluations recalculées, gains, centiles
- **Origine** : nouveau
- **Profil** : complet · durée 5442.9 s · 2026-12-12T09:27:19
- **Verdict** : OK

**Résultat clé** : gain en temps (Young) : η=0.01 → -0.4 ± 1.4 % ; η=0.05 → 24.8 ± 11.6 % ; η=0.2 → 89.1 ± 39.7 %

| η (s⁻¹) | Stratégie | Temps CVM ± IC95 (s) | Gain temps | Éval. recalculées | Gain recalculs | Plus lent que « aucun » | Loi identique |
|---|---|---|---|---|---|---|---|
| 0.01 | aucun | 12.98 ± 0.91 | — | 62 ± 25 | — | — | 300/300 |
| 0.01 | young | 13.04 ± 0.88 | -0.4 ± 1.4 % | 46 ± 19 | 25.6 ± 20.5 % | 44 % des runs | 300/300 |
| 0.02 | aucun | 14.37 ± 1.20 | — | 145 ± 48 | — | — | 300/300 |
| 0.02 | young | 13.90 ± 0.95 | 3.3 ± 3.5 % | 82 ± 23 | 43.5 ± 23.7 % | 58 % des runs | 300/300 |
| 0.05 | aucun | 21.20 ± 3.16 | — | 559 ± 175 | — | — | 300/300 |
| 0.05 | young | 15.94 ± 1.19 | 24.8 ± 11.6 % | 152 ± 35 | 72.9 ± 28.9 % | 79 % des runs | 300/300 |
| 0.1 | aucun | 39.52 ± 8.49 | — | 1587 ± 488 | — | — | 300/300 |
| 0.1 | young | 19.35 ± 1.61 | 51.0 ± 19.4 % | 283 ± 55 | 82.2 ± 29.8 % | 56 % des runs | 300/300 |
| 0.2 | aucun | 246.30 ± 98.96 | — | 12396 ± 5291 | — | — | 300/300 |
| 0.2 | young | 26.91 ± 2.70 | 89.1 ± 39.7 % | 539 ± 105 | 95.6 ± 42.4 % | 33 % des runs | 300/300 |

## Graphiques

![balayage.png](balayage.png)
