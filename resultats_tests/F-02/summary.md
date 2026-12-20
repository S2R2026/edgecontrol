# F-02 — Comparaison statistique avec GP

- **Domaine / cas** : Coût, comparaison statistique et choix / décision
- **But** : Décider sans ambiguïté si chaque variante est meilleure, équivalente ou moins bonne que GP : tests de Wilcoxon appariés par graine (correction de Holm) et taille d'effet (δ de Cliff) sur les critères clés.
- **Mesures** : p ajustés, δ de Cliff, verdict par critère (θ nominal, θ à budget égal, IAE sous bruit, ré-optimisation)
- **Origine** : B-01, B-02, C-01, D-04
- **Profil** : complet · durée 0.1 s · 2026-12-12T15:29:22
- **Verdict** : OK

**Résultat clé** : critères où la variante bat GP (Holm, α = 0.05) : GP-M 0/4, GP-R 0/4, GP-C 2/4, GP-MR 0/4, GP-MC 2/4, GP-CR 4/4, GP-MCR 2/4

Wilcoxon apparié bilatéral (par graine ou par run) de chaque variante contre GP, correction de Holm sur les 28 comparaisons, δ de Cliff (> 0 : la variante a plus souvent la plus petite valeur ; |δ| ≥ 0,33 effet moyen, ≥ 0,47 grand). Tous les critères sont des coûts (plus bas = meilleur).

| Configuration | θ nominal | θ à budget égal | IAE sous bruit 0,1 | Ré-optimisation (IAE total) |
|---|---|---|---|---|
| GP-M | équivalente (p = 1, δ = +0.28) | équivalente (p = 1, δ = -0.13) | équivalente (p = 1, δ = +0.06) | équivalente (p = 1, δ = -0.07) |
| GP-R | équivalente (p = 1, δ = -0.03) | équivalente (p = 1, δ = +0.20) | équivalente (p = 1, δ = -0.05) | équivalente (p = 1, δ = +0.05) |
| GP-C | meilleure (p = 9e-05, δ = +0.72) | meilleure (p = 0.0037, δ = +0.55) | équivalente (p = 0.4, δ = +0.32) | équivalente (p = 1, δ = +0.11) |
| GP-MR | équivalente (p = 1, δ = -0.17) | moins bonne (p = 0.00038, δ = -0.61) | équivalente (p = 1, δ = -0.17) | équivalente (p = 1, δ = -0.04) |
| GP-MC | meilleure (p = 9e-05, δ = +0.93) | équivalente (p = 0.8, δ = +0.33) | meilleure (p = 0.0033, δ = +0.68) | équivalente (p = 1, δ = +0.02) |
| GP-CR | meilleure (p = 0.00018, δ = +0.84) | meilleure (p = 0.037, δ = +0.59) | meilleure (p = 0.022, δ = +0.46) | meilleure (p = 0.021, δ = +0.32) |
| GP-MCR | meilleure (p = 6.9e-05, δ = +0.92) | équivalente (p = 0.4, δ = +0.44) | meilleure (p = 0.018, δ = +0.55) | équivalente (p = 1, δ = +0.16) |

## Graphiques

![graphique.png](graphique.png)
