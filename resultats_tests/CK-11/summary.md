# CK-11 — Carte de rentabilité du checkpoint

- **Domaine / cas** : Article — checkpointing (tâche générique) / analyse
- **But** : Situer la solution pour des pannes réalistes : gain selon le MTBF (20 s à 24 h) et la durée de la tâche (30 s à 24 h).
- **Mesures** : gain (%) selon MTBF, durée de la tâche et φc ; vérification Monte-Carlo
- **Origine** : nouveau
- **Profil** : complet · durée 80.8 s · 2026-12-12T07:32:20
- **Verdict** : OK

**Résultat clé** : avec φc = 0,5 s, le checkpoint fait gagner plus de 5 % dès que η·w ≥ 0.17 (tâche ≥ 0.17 × MTBF) ; pour une tâche de 30 s il faut un MTBF de moins de 180 s

Modèle exact pour des pannes exponentielles et p = 1 (chaque segment est indépendant), sans sauvegarde finale. « — » : tâche impossible à terminer sans checkpoint.

**φc = 0.01 s** — gain (%) du checkpoint (Young, p = 1) par rapport à « sans checkpoint »

| MTBF \ tâche | 30 s | 5 min | 30 min | 1 h | 6 h | 24 h |
|---|---|---|---|---|---|---|
| 20 s | 59 | 100 | 100 | 100 | 100 | 100 |
| 1 min | 23 | 97 | 100 | 100 | 100 | 100 |
| 5 min | 5 | 42 | 99 | 100 | 100 | 100 |
| 30 min | 1 | 8 | 42 | 69 | 100 | 100 |
| 1 h | 0 | 4 | 23 | 42 | 99 | 100 |
| 6 h | 0 | 1 | 4 | 8 | 42 | 93 |
| 24 h | 0 | 0 | 1 | 2 | 12 | 42 |

**φc = 0.5 s** — gain (%) du checkpoint (Young, p = 1) par rapport à « sans checkpoint »

| MTBF \ tâche | 30 s | 5 min | 30 min | 1 h | 6 h | 24 h |
|---|---|---|---|---|---|---|
| 20 s | 50 | 100 | 100 | 100 | 100 | 100 |
| 1 min | 16 | 96 | 100 | 100 | 100 | 100 |
| 5 min | 1 | 39 | 98 | 100 | 100 | 100 |
| 30 min | 0 | 6 | 40 | 68 | 100 | 100 |
| 1 h | 0 | 3 | 22 | 41 | 98 | 100 |
| 6 h | 0 | 0 | 3 | 7 | 41 | 92 |
| 24 h | 0 | -0 | 1 | 2 | 12 | 42 |

**φc = 5.0 s** — gain (%) du checkpoint (Young, p = 1) par rapport à « sans checkpoint »

| MTBF \ tâche | 30 s | 5 min | 30 min | 1 h | 6 h | 24 h |
|---|---|---|---|---|---|---|
| 20 s | 23 | 100 | 100 | 100 | 100 | 100 |
| 1 min | -2 | 95 | 100 | 100 | 100 | 100 |
| 5 min | 0 | 31 | 98 | 100 | 100 | 100 |
| 30 min | 0 | 2 | 37 | 66 | 100 | 100 |
| 1 h | 0 | 0 | 19 | 39 | 98 | 100 |
| 6 h | 0 | 0 | 2 | 6 | 41 | 92 |
| 24 h | 0 | 0 | 0 | 1 | 11 | 41 |

Vérification par Monte-Carlo (φc = 0,5 s) :

| MTBF | Tâche | p | Gain modèle (%) | Gain Monte-Carlo (%) |
|---|---|---|---|---|
| 20 s | 30 s | 1.0 | 50.2 | 50.7 ± 12.5 |
| 20 s | 30 s | 0.9 | 50.2 | 44.2 ± 13.3 |
| 1 min | 5 min | 1.0 | 96.2 | 95.9 ± 20.8 |
| 1 min | 5 min | 0.9 | 96.2 | 94.4 ± 20.9 |
| 5 min | 5 min | 1.0 | 38.7 | 42.2 ± 10.5 |
| 5 min | 5 min | 0.9 | 38.7 | 39.6 ± 10.7 |
| 5 min | 30 min | 1.0 | 98.4 | 98.3 ± 18.2 |
| 5 min | 30 min | 0.9 | 98.4 | 97.6 ± 18.2 |
| 1 h | 1 h | 1.0 | 40.9 | 44.2 ± 10.6 |
| 1 h | 1 h | 0.9 | 40.9 | 41.4 ± 10.7 |
| 1 h | 6 h | 1.0 | 98.5 | 98.4 ± 18.2 |
| 1 h | 6 h | 0.9 | 98.5 | 97.7 ± 18.2 |

## Graphiques

![carte_rentabilite.png](carte_rentabilite.png)
