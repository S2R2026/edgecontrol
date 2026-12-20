# C-03 — Tolérance au retard réseau de l'edge

- **Domaine / cas** : Robustesse des lois produites / robustesse
- **But** : Mesurer la tolérance des lois au retard aller-retour plant–CVM.
- **Mesures** : IAE, dépassement, part de lois instables
- **Origine** : lois de B-01 ; retard {0, 50, 100, 200, 400} ms
- **Profil** : complet · durée 6.7 s · 2026-12-12T13:01:07
- **Verdict** : À DISCUTER

**Résultat clé** : lois instables à 200 ms : GP 0 % ; plus que GP : GP-M, GP-R, GP-C, GP-MR, GP-MC, GP-CR, GP-MCR

Retard aller-retour plant–CVM, simulation de 15 s ; instable = divergence ou IAE > 50.

| Configuration | Instables 0 ms | Instables 50 ms | Instables 100 ms | Instables 200 ms | Instables 400 ms | IAE médian 200 ms |
|---|---|---|---|---|---|---|
| GP | 0 % | 0 % | 0 % | 0 % | 13 % | 2.581 |
| GP-M | 0 % | 0 % | 3 % | 7 % | 13 % | 2.191 |
| GP-R | 0 % | 0 % | 3 % | 3 % | 10 % | 2.572 |
| GP-C | 0 % | 3 % | 17 % | 20 % | 33 % | 2.504 |
| GP-MR | 0 % | 0 % | 3 % | 7 % | 20 % | 3.821 |
| GP-MC | 0 % | 0 % | 0 % | 17 % | 30 % | 1.674 |
| GP-CR | 0 % | 0 % | 3 % | 13 % | 40 % | 2.286 |
| GP-MCR | 0 % | 0 % | 3 % | 27 % | 37 % | 1.804 |

## Graphiques

![graphique.png](graphique.png)
