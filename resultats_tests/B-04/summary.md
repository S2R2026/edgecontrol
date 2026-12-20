# B-04 — Sensibilité aux hyperparamètres des variantes

- **Domaine / cas** : Qualité et fiabilité de la recherche / qualité
- **But** : Vérifier que le gain d'une variante ne tient pas à un réglage particulier : un paramètre varié à la fois autour du réglage nominal (M : période et budget DE ; R : exploration ε ; C : nombre de cas k et part de la population issue des cas).
- **Mesures** : θ médian et évaluations pour chaque réglage
- **Origine** : M : période {2, 5, 10}, budget {30, 60, 120} ; R : ε {0,05 ; 0,15 ; 0,3} ; C : k {1, 3, 5}, part {0,25 ; 0,5 ; 0,75}
- **Profil** : complet · durée 141.8 s · 2026-12-12T12:54:36
- **Verdict** : OK

**Résultat clé** : conclusion indépendante du réglage pour 3/5 paramètres (rl_epsilon, cbl_k, cbl_fraction)

Un paramètre varié à la fois autour du réglage nominal (en gras dans le plan), 15 graines ; GP standard sur les mêmes graines : θ médian 0.0993. « Indépendante du réglage » = la variante reste du même côté de GP pour toutes les valeurs.

| Variante | Paramètre | Valeur | θ médian | Δ vs GP | Évaluations médianes |
|---|---|---|---|---|---|
| GP-M | memetic_period | 2 | 0.1089 | +9.6 % | 1835 |
| GP-M | memetic_period | 5 | 0.0945 | -4.9 % | 1130 |
| GP-M | memetic_period | 10 | 0.0998 | +0.4 % | 725 |
| GP-M | memetic_budget | 30 | 0.0976 | -1.8 % | 875 |
| GP-M | memetic_budget | 60 | 0.0945 | -4.9 % | 1130 |
| GP-M | memetic_budget | 120 | 0.1011 | +1.8 % | 1250 |
| GP-R | rl_epsilon | 0.05 | 0.1052 | +5.9 % | 740 |
| GP-R | rl_epsilon | 0.15 | 0.1106 | +11.3 % | 740 |
| GP-R | rl_epsilon | 0.3 | 0.1195 | +20.3 % | 650 |
| GP-C | cbl_k | 1 | 0.0932 | -6.2 % | 605 |
| GP-C | cbl_k | 3 | 0.0906 | -8.8 % | 785 |
| GP-C | cbl_k | 5 | 0.0937 | -5.7 % | 650 |
| GP-C | cbl_fraction | 0.25 | 0.0971 | -2.3 % | 560 |
| GP-C | cbl_fraction | 0.5 | 0.0906 | -8.8 % | 785 |
| GP-C | cbl_fraction | 0.75 | 0.0934 | -6.0 % | 695 |

## Graphiques

![graphique.png](graphique.png)
