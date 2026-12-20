# GC-06 — GP sous pannes : durée de l'optimisation

- **Domaine / cas** : Article — GP + checkpointing / pannes
- **But** : Isoler l'effet de la durée de l'optimisation (arrêt par stagnation désactivé) : à partir de quelle durée relative au MTBF le checkpoint de GP est rentable.
- **Mesures** : gain en temps et en évaluations selon la durée
- **Origine** : nouveau
- **Profil** : complet · durée 6101.6 s · 2026-12-12T11:09:02
- **Verdict** : OK

**Résultat clé** : gain en temps (Young), tâche GP complète : 8 s → 0.2 ± 3.3 % ; 15 s → 19.0 ± 5.9 % ; 30 s → 45.4 ± 7.7 % ; 45 s → 65.5 ± 10.4 %

Arrêt par stagnation désactivé : GP exécute toutes ses générations, la durée de la tâche vaut lg / mips.

| lg (MI) | Stratégie | Temps CVM ± IC95 (s) | Gain temps | Éval. recalculées | Gain recalculs | Plus lent que « aucun » | Loi identique |
|---|---|---|---|---|---|---|---|
| 15000.0 | aucun | 9.63 ± 0.45 | — | 405 ± 93 | — | — | 300/300 |
| 15000.0 | young | 9.61 ± 0.34 | 0.2 ± 3.3 % | 287 ± 64 | 29.2 ± 17.3 % | 92 % des runs | 300/300 |
| 30000.0 | aucun | 24.96 ± 1.64 | — | 1180 ± 201 | — | — | 300/300 |
| 30000.0 | young | 20.21 ± 0.57 | 19.0 ± 5.9 % | 391 ± 65 | 66.8 ± 15.5 % | 64 % des runs | 300/300 |
| 60000.0 | aucun | 77.32 ± 5.90 | — | 3078 ± 389 | — | — | 300/300 |
| 60000.0 | young | 42.24 ± 1.54 | 45.4 ± 7.7 % | 516 ± 94 | 83.2 ± 12.7 % | 36 % des runs | 300/300 |
| 90000.0 | aucun | 189.65 ± 19.41 | — | 6474 ± 874 | — | — | 300/300 |
| 90000.0 | young | 65.50 ± 2.39 | 65.5 ± 10.4 % | 629 ± 100 | 90.3 ± 13.7 % | 26 % des runs | 300/300 |

## Graphiques

![balayage.png](balayage.png)
