# F-01 — Coût de calcul des variantes

- **Domaine / cas** : Coût, comparaison statistique et choix / mesure
- **But** : Chiffrer le prix des enrichissements : évaluations, temps réel et temps CVM simulé par run, part des évaluations consommées par la DE, surcoût relatif à GP.
- **Mesures** : évaluations, temps réel (s), temps CVM simulé (s), part DE (%), surcoût (%)
- **Origine** : réanalyse de B-01
- **Profil** : complet · durée 0.0 s · 2026-12-12T15:29:22
- **Verdict** : OK

**Résultat clé** : coût médian GP 785 évaluations (9.8 s CVM) ; au-delà de ×2 : GP-MCR

Réanalyse de B-01 (médianes). Temps CVM simulé = évaluations × 0.0125 s (25 MI sur 2 000 MIPS) ; temps réel mesuré sur cette machine.

| Configuration | Évaluations | Rapport à GP | Temps CVM (s) | Temps réel (s) | Part DE | Générations |
|---|---|---|---|---|---|---|
| GP | 785 | ×1.00 | 9.8 | 4.95 | 0 % | 16 |
| GP-M | 1265 | ×1.61 | 15.8 | 8.42 | 32 % | 18 |
| GP-R | 740 | ×0.94 | 9.2 | 4.63 | 0 % | 15 |
| GP-C | 762 | ×0.97 | 9.5 | 5.23 | 0 % | 16 |
| GP-MR | 785 | ×1.00 | 9.8 | 4.77 | 40 % | 14 |
| GP-MC | 1130 | ×1.44 | 14.1 | 7.77 | 42 % | 13 |
| GP-CR | 852 | ×1.09 | 10.7 | 5.98 | 0 % | 18 |
| GP-MCR | 1812 | ×2.31 | 22.7 | 11.22 | 34 % | 18 |

## Graphiques

![graphique.png](graphique.png)
