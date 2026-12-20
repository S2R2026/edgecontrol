# B-01 — Qualité nominale des lois par variante (ablation)

- **Domaine / cas** : Qualité et fiabilité de la recherche / qualité
- **But** : Comparer les huit configurations (GP et ses variantes seules ou combinées) dans les conditions de l'article : même population, mêmes générations, même arrêt par stagnation, mêmes graines.
- **Mesures** : θ, IAE, dépassement, erreur finale, énergie, chatter, évaluations, temps de calcul ; lois (laws.json)
- **Origine** : 8 configurations × 30 graines appariées, plant nominal, base de cas A-03
- **Profil** : complet · durée 170.5 s · 2026-12-19T13:01:45
- **Verdict** : OK

**Résultat clé** : meilleur θ médian : GP-MCR (0.0899, -16.7 % vs GP 0.1079)

Huit configurations, 30 graines appariées, conditions de l'article (population 40, 50 générations, arrêt par stagnation). p = test de Wilcoxon apparié bilatéral contre GP (non corrigé ; correction de Holm en F-02). Évaluations = coût total, DE comprise.

| Configuration | θ médian | Δ médiane vs GP | Runs meilleurs que GP | p (Wilcoxon) | θ moyen ± IC95 | IAE | Énergie | Chatter | Évaluations |
|---|---|---|---|---|---|---|---|---|---|
| GP | 0.1079 | — | — | — | 0.1191 ± 0.0131 | 1.93 ± 0.28 | 31.50 ± 2.53 | 1.52 ± 1.50 | 944 ± 178 |
| GP-M | 0.0976 | -9.6 % | 18/30 | 0.11 | 0.1076 ± 0.0102 | 1.64 ± 0.26 | 32.55 ± 2.05 | 0.94 ± 0.88 | 1634 ± 355 |
| GP-R | 0.1087 | +0.7 % | 14/30 | 0.819 | 0.1214 ± 0.0128 | 1.92 ± 0.27 | 31.40 ± 2.22 | 0.44 ± 0.18 | 857 ± 152 |
| GP-C | 0.0932 | -13.6 % | 28/30 | 3.34e-06 | 0.0917 ± 0.0020 | 1.31 ± 0.11 | 35.71 ± 2.12 | 0.78 ± 0.18 | 815 ± 132 |
| GP-MR | 0.1174 | +8.8 % | 11/30 | 0.103 | 0.1388 ± 0.0174 | 2.19 ± 0.36 | 29.80 ± 2.12 | 0.34 ± 0.11 | 1012 ± 225 |
| GP-MC | 0.0900 | -16.6 % | 27/30 | 3.34e-06 | 0.0888 ± 0.0010 | 1.14 ± 0.06 | 35.14 ± 0.67 | 0.81 ± 0.06 | 1300 ± 216 |
| GP-CR | 0.0900 | -16.6 % | 27/30 | 7.33e-06 | 0.0900 ± 0.0017 | 1.28 ± 0.10 | 35.12 ± 1.33 | 0.81 ± 0.16 | 1028 ± 188 |
| GP-MCR | 0.0899 | -16.7 % | 29/30 | 2.48e-06 | 0.0880 ± 0.0016 | 1.20 ± 0.08 | 35.43 ± 1.08 | 0.82 ± 0.10 | 1700 ± 318 |

## Graphiques

![graphique.png](graphique.png)
