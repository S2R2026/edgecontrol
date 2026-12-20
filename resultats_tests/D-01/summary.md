# D-01 — Ré-optimisation après un changement du procédé

- **Domaine / cas** : Ré-optimisation en ligne / ré-optimisation
- **But** : Reproduire le scénario de l'article (section 4.1) : le procédé change (raideur doublée), la loi en place se dégrade, GP ré-optimise. Comparer le démarrage à froid, le démarrage depuis la population stockée (article) et l'initialisation à base de cas, avec et sans M et R.
- **Mesures** : θ après G générations, évaluations pour retrouver la qualité de la loi d'origine, θ de l'ancienne loi
- **Origine** : k : 2 → 4 ; stratégies froid / population stockée / CBL ; 8 configurations ; 30 runs
- **Profil** : complet · durée 763.9 s · 2026-12-12T13:15:42
- **Verdict** : OK

**Résultat clé** : plus rapide jusqu'à la cible : GP-MC (cas), 245 évaluations contre 2928 pour GP à froid (+92 %)

Procédé k : 2 → 4. Ancienne loi sur le nouveau procédé : θ médian 0.2894. Budget égal de 3000 évaluations, 30 runs appariés. Cible = θ final médian de GP à froid (0.1754). θ précoce = après 750 évaluations. p = Wilcoxon apparié du θ final contre GP à froid.

| Configuration (démarrage) | θ précoce | θ final | p | Cible atteinte | Évaluations jusqu'à la cible |
|---|---|---|---|---|---|
| GP (froid) | 0.2148 | 0.1754 | — | 15/30 | 2928 |
| GP (population) | 0.1819 | 0.1719 | 0.00585 | 25/30 | 2000 |
| GP-C (cas) | 0.1754 | 0.1697 | 5.48e-06 | 30/30 | 762 |
| GP-M (froid) | 0.2147 | 0.1722 | 0.195 | 23/30 | 2000 |
| GP-M (population) | 0.1831 | 0.1742 | 0.524 | 18/30 | 2638 |
| GP-MC (cas) | 0.1722 | 0.1704 | 8.88e-06 | 30/30 | 245 |
| GP-R (froid) | 0.1913 | 0.1731 | 0.225 | 21/30 | 2360 |
| GP-R (population) | 0.1834 | 0.1740 | 0.565 | 20/30 | 2112 |
| GP-CR (cas) | 0.1731 | 0.1689 | 4.5e-06 | 30/30 | 470 |
| GP-MR (froid) | 0.2101 | 0.1825 | 0.00349 | 6/30 | > budget |
| GP-MR (population) | 0.1825 | 0.1770 | 0.118 | 13/30 | > budget |
| GP-MCR (cas) | 0.1725 | 0.1701 | 5.48e-06 | 30/30 | 425 |

## Graphiques

![graphique.png](graphique.png)
