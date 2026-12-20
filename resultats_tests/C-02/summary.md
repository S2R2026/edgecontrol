# C-02 — Rejet de perturbation

- **Domaine / cas** : Robustesse des lois produites / robustesse
- **But** : Mesurer le retour à la consigne après un choc sur la position en régime établi.
- **Mesures** : temps de retour dans la bande des 5 %, écart maximal, IAE après le choc
- **Origine** : lois de B-01 ; chocs {0,2 ; 0,5 ; 1} à t = 10 s, simulation de 25 s
- **Profil** : complet · durée 7.6 s · 2026-12-12T13:00:59
- **Verdict** : OK

**Résultat clé** : choc 0,5 : temps de retour médian GP 15.00 s ; plus lent que GP : aucune variante

Choc sur la position à t = 10 s, simulation de 25 s, lois de B-01 (médianes).

| Configuration | Choc | Temps de retour (s) | Écart maximal | IAE après |
|---|---|---|---|---|
| GP | 0.2 | 15.00 | 0.312 | 1.630 |
| GP | 0.5 | 15.00 | 0.612 | 1.913 |
| GP | 1.0 | 15.00 | 1.112 | 2.553 |
| GP-M | 0.2 | 15.00 | 0.270 | 1.156 |
| GP-M | 0.5 | 15.00 | 0.561 | 1.376 |
| GP-M | 1.0 | 15.00 | 1.071 | 1.978 |
| GP-R | 0.2 | 15.00 | 0.289 | 1.477 |
| GP-R | 0.5 | 15.00 | 0.582 | 1.677 |
| GP-R | 1.0 | 15.00 | 1.082 | 2.068 |
| GP-C | 0.2 | 15.00 | 0.253 | 0.912 |
| GP-C | 0.5 | 15.00 | 0.553 | 1.142 |
| GP-C | 1.0 | 15.00 | 1.053 | 1.671 |
| GP-MR | 0.2 | 15.00 | 0.319 | 1.443 |
| GP-MR | 0.5 | 15.00 | 0.584 | 2.004 |
| GP-MR | 1.0 | 15.00 | 1.084 | 2.696 |
| GP-MC | 0.2 | 15.00 | 0.252 | 1.034 |
| GP-MC | 0.5 | 15.00 | 0.552 | 1.386 |
| GP-MC | 1.0 | 15.00 | 1.052 | 1.444 |
| GP-CR | 0.2 | 15.00 | 0.265 | 1.129 |
| GP-CR | 0.5 | 15.00 | 0.565 | 1.330 |
| GP-CR | 1.0 | 15.00 | 1.065 | 1.710 |
| GP-MCR | 0.2 | 15.00 | 0.253 | 1.022 |
| GP-MCR | 0.5 | 15.00 | 0.553 | 1.464 |
| GP-MCR | 1.0 | 15.00 | 1.053 | 1.504 |

## Graphiques

![graphique.png](graphique.png)
