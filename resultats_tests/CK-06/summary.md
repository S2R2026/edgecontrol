# CK-06 — Coûts de reprise ε et δ

- **Domaine / cas** : Article — checkpointing (tâche générique) / pannes
- **But** : Vérifier que le gain ne dépend pas d'un choix arbitraire des durées de rollback ε et de redémarrage δ.
- **Mesures** : temps moyen avec et sans checkpoint, gain
- **Origine** : nouveau
- **Profil** : complet · durée 5.2 s · 2026-12-12T07:30:24
- **Verdict** : OK

**Résultat clé** : gain Young entre 35.0 et 54.8 % selon ε et δ

| ε (s) | δ (s) | Stratégie | Temps ± IC95 (s) | Gain (%) |
|---|---|---|---|---|
| 0.1 | 2 | aucun | 75.82 ± 3.23 | — |
| 0.1 | 2 | young | 41.76 ± 0.76 | 44.9 ± 4.3 |
| 0.5 | 2 | aucun | 75.82 ± 3.23 | — |
| 0.5 | 2 | young | 42.37 ± 0.78 | 44.1 ± 4.3 |
| 1 | 2 | aucun | 75.82 ± 3.23 | — |
| 1 | 2 | young | 43.14 ± 0.81 | 43.1 ± 4.3 |
| 2 | 2 | aucun | 75.82 ± 3.23 | — |
| 2 | 2 | young | 44.69 ± 0.87 | 41.1 ± 4.2 |
| 5 | 2 | aucun | 75.82 ± 3.23 | — |
| 5 | 2 | young | 49.32 ± 1.06 | 35.0 ± 4.2 |
| 0.5 | 0.5 | aucun | 70.69 ± 2.90 | — |
| 0.5 | 0.5 | young | 41.58 ± 0.73 | 41.2 ± 4.1 |
| 0.5 | 1 | aucun | 72.40 ± 3.01 | — |
| 0.5 | 1 | young | 41.85 ± 0.74 | 42.2 ± 4.2 |
| 0.5 | 5 | aucun | 86.07 ± 3.90 | — |
| 0.5 | 5 | young | 43.95 ± 0.91 | 48.9 ± 4.6 |
| 0.5 | 10 | aucun | 103.15 ± 5.03 | — |
| 0.5 | 10 | young | 46.59 ± 1.14 | 54.8 ± 4.9 |

## Graphiques

![couts_de_reprise.png](couts_de_reprise.png)
