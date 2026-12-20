# CK-10 — Validité du modèle analytique H(K)

- **Domaine / cas** : Article — checkpointing (tâche générique) / validation
- **But** : Délimiter le domaine où le modèle analytique prédit correctement le temps de complétion (grille η × p).
- **Mesures** : écart relatif (%) entre H(K*) et la simulation
- **Origine** : article (Table 11), étendu
- **Profil** : complet · durée 7.6 s · 2026-12-12T07:30:58
- **Verdict** : OK

**Résultat clé** : écart ≤ 10 % pour 13/20 configurations ; pire écart -86 % (η = 0.1, p = 0.0)

| η | p | H(K*) (s) | Monte-Carlo ± IC95 (s) | Écart (%) |
|---|---|---|---|---|
| 0.005 | 0 | 32.6 | 33.47 ± 0.52 | -2.73 |
| 0.005 | 0.5 | 32.4 | 32.85 ± 0.43 | -1.26 |
| 0.005 | 0.9 | 32.3 | 32.20 ± 0.30 | 0.437 |
| 0.005 | 1 | 32.3 | 32.08 ± 0.27 | 0.734 |
| 0.01 | 0 | 33.9 | 37.20 ± 0.80 | -8.93 |
| 0.01 | 0.5 | 33.6 | 35.27 ± 0.64 | -4.66 |
| 0.01 | 0.9 | 33.4 | 33.40 ± 0.34 | 0.101 |
| 0.01 | 1 | 33.4 | 32.95 ± 0.24 | 1.31 |
| 0.02 | 0 | 36.1 | 45.49 ± 1.42 | -20.7 |
| 0.02 | 0.5 | 35.6 | 40.07 ± 0.94 | -11.2 |
| 0.02 | 0.9 | 35.2 | 35.69 ± 0.43 | -1.49 |
| 0.02 | 1 | 35 | 34.73 ± 0.29 | 0.924 |
| 0.05 | 0 | 41.6 | 90.30 ± 4.18 | -53.9 |
| 0.05 | 0.5 | 40.2 | 60.21 ± 2.18 | -33.2 |
| 0.05 | 0.9 | 39.1 | 42.37 ± 0.78 | -7.78 |
| 0.05 | 1 | 38.8 | 38.79 ± 0.32 | 0.0153 |
| 0.1 | 0 | 50.3 | 362.56 ± 21.70 | -86.1 |
| 0.1 | 0.5 | 47.1 | 123.88 ± 6.03 | -62 |
| 0.1 | 0.9 | 44.6 | 53.53 ± 1.34 | -16.6 |
| 0.1 | 1 | 44 | 43.94 ± 0.39 | 0.109 |

## Graphiques

![ecart_modele.png](ecart_modele.png)
