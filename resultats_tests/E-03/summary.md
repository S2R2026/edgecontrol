# E-03 — Gain du checkpoint sous pannes par variante

- **Domaine / cas** : Compatibilité avec le checkpointing / pannes
- **But** : Vérifier que le bénéfice principal de l'article (temps CVM et évaluations recalculées réduits) est conservé pour chaque variante, avec une durée d'unité proportionnelle aux évaluations réellement faites.
- **Mesures** : temps CVM, évaluations recalculées, gains appariés sans checkpoint / Young / une sauvegarde par génération
- **Origine** : η = 0,05 ; φc = 0,5 ; p = 0,9 ; 8 configurations × 100 runs appariés
- **Profil** : complet · durée 3115.1 s · 2026-12-12T15:15:31
- **Verdict** : OK

**Résultat clé** : gain de temps CVM (Young) : GP 21.5 ± 20.5 % ; significatif pour 8/8 configurations

η = 0,05 s⁻¹, φc = 0,5 s, p = 0,9, ε = 0,5 s, δ = 2 s ; 100 runs appariés par configuration. Gain = réduction appariée du temps CVM par rapport à « sans checkpoint ». Loi identique = même loi pour les trois stratégies.

| Configuration | Stratégie | Temps CVM (s) | 99ᵉ centile (s) | Éval. recalculées | Gain | Loi identique |
|---|---|---|---|---|---|---|
| GP | sans checkpoint | 20.67 ± 5.48 | 123.8 | 609 ± 325 | — | 100/100 |
| GP | Young | 16.22 ± 2.34 | 70.9 | 237 ± 92 | 21.5 ± 20.5 % |  |
| GP | une sauvegarde par génération | 24.42 ± 3.02 | 71.4 | 146 ± 59 | -18.1 ± 20.8 % |  |
| GP-M | sans checkpoint | 47.72 ± 13.17 | 344.7 | 2070 ± 868 | — | 100/100 |
| GP-M | Young | 26.60 ± 4.06 | 87.6 | 423 ± 177 | 44.2 ± 23.5 % |  |
| GP-M | une sauvegarde par génération | 38.49 ± 6.22 | 148.4 | 505 ± 215 | 19.3 ± 23.8 % |  |
| GP-R | sans checkpoint | 19.48 ± 3.93 | 88.6 | 506 ± 203 | — | 100/100 |
| GP-R | Young | 16.02 ± 2.20 | 56.7 | 198 ± 69 | 17.8 ± 12.8 % |  |
| GP-R | une sauvegarde par génération | 24.00 ± 3.02 | 76.7 | 106 ± 44 | -23.2 ± 11.0 % |  |
| GP-C | sans checkpoint | 14.68 ± 2.45 | 63.9 | 322 ± 133 | — | 100/100 |
| GP-C | Young | 12.96 ± 1.31 | 30.8 | 151 ± 50 | 11.7 ± 11.5 % |  |
| GP-C | une sauvegarde par génération | 19.59 ± 1.79 | 42.2 | 87 ± 30 | -33.4 ± 11.4 % |  |
| GP-MR | sans checkpoint | 29.53 ± 8.46 | 219.6 | 1076 ± 529 | — | 100/100 |
| GP-MR | Young | 20.19 ± 3.97 | 59.6 | 320 ± 161 | 31.6 ± 23.4 % |  |
| GP-MR | une sauvegarde par génération | 26.32 ± 4.39 | 74.1 | 208 ± 108 | 10.9 ± 23.0 % |  |
| GP-MC | sans checkpoint | 41.96 ± 17.33 | 213.5 | 1772 ± 1233 | — | 100/100 |
| GP-MC | Young | 24.49 ± 2.98 | 65.3 | 374 ± 114 | 41.6 ± 36.7 % |  |
| GP-MC | une sauvegarde par génération | 31.33 ± 4.03 | 120.7 | 317 ± 131 | 25.3 ± 36.3 % |  |
| GP-CR | sans checkpoint | 23.22 ± 4.37 | 89.7 | 701 ± 240 | — | 100/100 |
| GP-CR | Young | 17.33 ± 1.89 | 39.6 | 214 ± 58 | 25.4 ± 13.8 % |  |
| GP-CR | une sauvegarde par génération | 25.99 ± 3.12 | 57.4 | 113 ± 45 | -12.0 ± 12.3 % |  |
| GP-MCR | sans checkpoint | 88.69 ± 36.79 | 745.0 | 4891 ± 2653 | — | 100/100 |
| GP-MCR | Young | 33.94 ± 5.17 | 104.9 | 705 ± 235 | 61.7 ± 38.8 % |  |
| GP-MCR | une sauvegarde par génération | 40.03 ± 4.98 | 112.4 | 480 ± 157 | 54.9 ± 38.7 % |  |

## Graphiques

![graphique.png](graphique.png)
