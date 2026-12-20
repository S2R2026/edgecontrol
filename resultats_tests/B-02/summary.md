# B-02 — Convergence à budget d'évaluations égal

- **Domaine / cas** : Qualité et fiabilité de la recherche / qualité
- **But** : Rendre la comparaison équitable : chaque configuration dispose du même nombre d'évaluations de θ (3 000), arrêt par stagnation désactivé ; courbe θ(évaluations) et nombre d'évaluations pour atteindre une cible.
- **Mesures** : θ final, θ(évaluations) médian, aire sous la courbe, évaluations pour atteindre la cible θ*
- **Origine** : cible θ* = θ médian de GP en A-01 ; 8 configurations × 30 graines
- **Profil** : complet · durée 452.5 s · 2026-12-19T13:09:21
- **Verdict** : OK

**Résultat clé** : à budget égal (3000 évaluations) : meilleur GP-CR θ médian 0.0813 (-9.5 % vs GP) ; cible θ* = 0.1079 atteinte par GP 29/30

Budget de 3000 évaluations de θ pour chaque configuration, arrêt par stagnation désactivé ; 30 graines appariées. Cible θ* = θ médian de GP en A-01 (0.1079). Aire = moyenne du meilleur θ sur la grille d'évaluations (plus bas = convergence plus rapide).

| Configuration | θ final médian | Δ vs GP | p (Wilcoxon) | Aire θ(évaluations) Δ vs GP | Cible atteinte | Évaluations médianes jusqu'à la cible |
|---|---|---|---|---|---|---|
| GP | 0.0899 | — | — | — | 29/30 | 852 |
| GP-M | 0.0921 | +2.4 % | 0.355 | +1.7 % | 27/30 | 995 |
| GP-R | 0.0861 | -4.3 % | 0.537 | +1.4 % | 29/30 | 740 |
| GP-C | 0.0822 | -8.6 % | 0.000167 | -19.1 % | 30/30 | 65 |
| GP-MR | 0.1044 | +16.1 % | 1.56e-05 | +9.7 % | 16/30 | 2188 |
| GP-MC | 0.0883 | -1.9 % | 0.0532 | -18.0 % | 30/30 | 185 |
| GP-CR | 0.0813 | -9.5 % | 0.00203 | -19.5 % | 30/30 | 65 |
| GP-MCR | 0.0874 | -2.8 % | 0.0237 | -18.2 % | 30/30 | 65 |

## Graphiques

![graphique.png](graphique.png)
