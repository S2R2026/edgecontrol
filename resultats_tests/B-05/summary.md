# B-05 — Effet du budget de calcul

- **Domaine / cas** : Qualité et fiabilité de la recherche / qualité
- **But** : Situer l'intérêt des variantes selon la puissance disponible sur la CVM : budgets d'évaluations de 500 à 4 000 pour GP et les variantes seules et complète.
- **Mesures** : θ médian ± IC95 selon le budget
- **Origine** : budgets {500, 1000, 2000, 4000} évaluations ; GP, GP-M, GP-R, GP-C, GP-MCR
- **Profil** : complet · durée 357.0 s · 2026-12-12T13:00:35
- **Verdict** : OK

**Résultat clé** : budget à partir duquel la variante bat GP : GP-M 500, GP-R 4000, GP-C 500, GP-MCR 500

θ médian selon le budget d'évaluations (15 graines, arrêt par stagnation désactivé).

| Configuration | 500 év. | 1000 év. | 2000 év. | 4000 év. |
|---|---|---|---|---|
| GP | 0.1195 | 0.0999 | 0.0903 | 0.0859 |
| GP-M | 0.1124 | 0.1021 | 0.0933 | 0.0891 |
| GP-R | 0.1403 | 0.1068 | 0.0930 | 0.0831 |
| GP-C | 0.0943 | 0.0906 | 0.0866 | 0.0796 |
| GP-MCR | 0.0902 | 0.0892 | 0.0883 | 0.0883 |

## Graphiques

![graphique.png](graphique.png)
