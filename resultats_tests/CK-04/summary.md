# CK-04 — Sensibilité au coût de sauvegarde φc

- **Domaine / cas** : Article — checkpointing (tâche générique) / pannes
- **But** : Trouver le coût de sauvegarde au-delà duquel le checkpoint est perdant et vérifier que le modèle, avec l'option « sans checkpoint », le détecte.
- **Mesures** : temps moyen, gain, stratégie conseillée par le modèle
- **Origine** : article (Tables 9 et 11)
- **Profil** : complet · durée 6.1 s · 2026-12-12T07:30:10
- **Verdict** : OK

**Résultat clé** : le modèle avec option K = 0 conseille « sans checkpoint » pour 4 configurations ; K* perdant non détecté : 0

| η | φc (s) | Stratégie | Temps ± IC95 (s) | Gain (%) | H(K*) | H sans ckpt | Choix du modèle |
|---|---|---|---|---|---|---|---|
| 0.01 | 0.1 | aucun | 35.63 ± 0.70 | — | 31.6 | 35.7 | K=7 |
| 0.01 | 0.1 | young | 32.19 ± 0.27 | 9.7 ± 1.8 | 31.6 | 35.7 | K=7 |
| 0.01 | 0.1 | K* | 32.19 ± 0.27 | 9.7 ± 1.8 | 31.6 | 35.7 | K=7 |
| 0.01 | 0.5 | aucun | 35.63 ± 0.70 | — | 33.4 | 35.7 | K=3 |
| 0.01 | 0.5 | young | 33.40 ± 0.34 | 6.3 ± 1.6 | 33.4 | 35.7 | K=3 |
| 0.01 | 0.5 | K* | 33.40 ± 0.34 | 6.3 ± 1.6 | 33.4 | 35.7 | K=3 |
| 0.01 | 1 | aucun | 35.63 ± 0.70 | — | 34.9 | 35.7 | K=2 |
| 0.01 | 1 | young | 34.26 ± 0.42 | 3.9 ± 1.4 | 34.9 | 35.7 | K=2 |
| 0.01 | 1 | K* | 34.33 ± 0.42 | 3.6 ± 1.4 | 34.9 | 35.7 | K=2 |
| 0.01 | 2 | aucun | 35.63 ± 0.70 | — | 37.3 | 35.7 | sans checkpoint |
| 0.01 | 2 | young | 36.08 ± 0.53 | -1.2 ± 1.3 | 37.3 | 35.7 | sans checkpoint |
| 0.01 | 2 | K* | 35.50 ± 0.43 | 0.4 ± 1.4 | 37.3 | 35.7 | sans checkpoint |
| 0.01 | 5 | aucun | 35.63 ± 0.70 | — | 42.2 | 35.7 | sans checkpoint |
| 0.01 | 5 | young | 35.63 ± 0.70 | 0.0 ± 0.0 | 42.2 | 35.7 | sans checkpoint |
| 0.01 | 5 | K* | 35.63 ± 0.70 | 0.0 ± 0.0 | 42.2 | 35.7 | sans checkpoint |
| 0.01 | 10 | aucun | 35.63 ± 0.70 | — | 49.5 | 35.7 | sans checkpoint |
| 0.01 | 10 | young | 35.63 ± 0.70 | 0.0 ± 0.0 | 49.5 | 35.7 | sans checkpoint |
| 0.01 | 10 | K* | 35.63 ± 0.70 | 0.0 ± 0.0 | 49.5 | 35.7 | sans checkpoint |
| 0.05 | 0.1 | aucun | 75.82 ± 3.23 | — | 34.3 | 76.6 | K=16 |
| 0.05 | 0.1 | young | 37.28 ± 0.64 | 50.8 ± 4.4 | 34.3 | 76.6 | K=16 |
| 0.05 | 0.1 | K* | 37.28 ± 0.64 | 50.8 ± 4.4 | 34.3 | 76.6 | K=16 |
| 0.05 | 0.5 | aucun | 75.82 ± 3.23 | — | 39.1 | 76.6 | K=7 |
| 0.05 | 0.5 | young | 42.37 ± 0.78 | 44.1 ± 4.3 | 39.1 | 76.6 | K=7 |
| 0.05 | 0.5 | K* | 42.37 ± 0.78 | 44.1 ± 4.3 | 39.1 | 76.6 | K=7 |
| 0.05 | 1 | aucun | 75.82 ± 3.23 | — | 43.3 | 76.6 | K=5 |
| 0.05 | 1 | young | 46.33 ± 0.92 | 38.9 ± 4.2 | 43.3 | 76.6 | K=5 |
| 0.05 | 1 | K* | 46.06 ± 0.91 | 39.2 ± 4.2 | 43.3 | 76.6 | K=5 |
| 0.05 | 2 | aucun | 75.82 ± 3.23 | — | 50.2 | 76.6 | K=4 |
| 0.05 | 2 | young | 54.62 ± 1.32 | 28.0 ± 4.2 | 50.2 | 76.6 | K=4 |
| 0.05 | 2 | K* | 51.57 ± 1.10 | 32.0 ± 4.2 | 50.2 | 76.6 | K=4 |
| 0.05 | 5 | aucun | 75.82 ± 3.23 | — | 69.2 | 76.6 | K=3 |
| 0.05 | 5 | young | 65.29 ± 2.01 | 13.9 ± 4.0 | 69.2 | 76.6 | K=3 |
| 0.05 | 5 | K* | 66.38 ± 1.69 | 12.5 ± 4.0 | 69.2 | 76.6 | K=3 |
| 0.05 | 10 | aucun | 75.82 ± 3.23 | — | 103 | 76.6 | sans checkpoint |
| 0.05 | 10 | young | 75.82 ± 3.23 | 0.0 ± 0.0 | 103 | 76.6 | sans checkpoint |
| 0.05 | 10 | K* | 84.11 ± 2.92 | -10.9 ± 3.5 | 103 | 76.6 | sans checkpoint |

## Graphiques

![balayage.png](balayage.png)
