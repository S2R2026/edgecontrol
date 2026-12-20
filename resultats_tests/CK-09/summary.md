# CK-09 — Granularité de la tâche

- **Domaine / cas** : Article — checkpointing (tâche générique) / validation
- **But** : Vérifier que le découpage de la tâche en unités (seuls instants où l'on peut sauvegarder) ne fausse pas les résultats.
- **Mesures** : temps moyen Young / φ/K* / sans checkpoint pour 15 à 240 unités
- **Origine** : nouveau
- **Profil** : complet · durée 10.5 s · 2026-12-12T07:30:50
- **Verdict** : OK

**Résultat clé** : temps Young de 42.7 s (15 unités) à 42.4 s (240 unités)

| Unités | Durée d'une unité (s) | Stratégie | Temps ± IC95 (s) | Gain (%) |
|---|---|---|---|---|
| 15 | 2 | aucun | 75.82 ± 3.23 | — |
| 15 | 2 | young | 42.70 ± 0.84 | 43.7 ± 4.3 |
| 15 | 2 | K* | 42.70 ± 0.84 | 43.7 ± 4.3 |
| 30 | 1 | aucun | 75.82 ± 3.23 | — |
| 30 | 1 | young | 42.20 ± 0.77 | 44.3 ± 4.3 |
| 30 | 1 | K* | 42.20 ± 0.77 | 44.3 ± 4.3 |
| 60 | 0.5 | aucun | 75.82 ± 3.23 | — |
| 60 | 0.5 | young | 42.37 ± 0.78 | 44.1 ± 4.3 |
| 60 | 0.5 | K* | 42.37 ± 0.78 | 44.1 ± 4.3 |
| 120 | 0.25 | aucun | 75.82 ± 3.23 | — |
| 120 | 0.25 | young | 42.37 ± 0.78 | 44.1 ± 4.3 |
| 120 | 0.25 | K* | 42.37 ± 0.78 | 44.1 ± 4.3 |
| 240 | 0.125 | aucun | 75.82 ± 3.23 | — |
| 240 | 0.125 | young | 42.37 ± 0.78 | 44.1 ± 4.3 |
| 240 | 0.125 | K* | 42.32 ± 0.77 | 44.2 ± 4.3 |

## Graphiques

![balayage.png](balayage.png)
