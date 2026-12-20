# C-05 — Stabilité sur un horizon long

- **Domaine / cas** : Robustesse des lois produites / robustesse
- **But** : Vérifier que les lois, optimisées sur 10 s, restent stables sur 200 s (une loi qui dérive ne doit pas être déployée).
- **Mesures** : erreur moyenne des 10 dernières secondes à 10 s et à 200 s, part de lois instables
- **Origine** : lois de B-01 ; critère : erreur à 200 s ≤ max(0,2 ; 3 × erreur à 10 s)
- **Profil** : complet · durée 8.2 s · 2026-12-19T13:09:45
- **Verdict** : À DISCUTER

**Résultat clé** : lois stables sur 200 s : GP 100 % ; moins que GP : GP-R, GP-MR

Erreur moyenne des 10 dernières secondes sur 10 s et sur 200 s ; stable si l'erreur à 200 s ≤ max(0,2 ; 3 × erreur à 10 s). Une loi instable ne doit pas être déployée (règle de remplacement de D-04).

| Configuration | Lois stables | Erreur médiane 10 s | Erreur médiane 200 s |
|---|---|---|---|
| GP | 100 % | 0.1881 | 0.0884 |
| GP-M | 100 % | 0.1397 | 0.0686 |
| GP-R | 97 % | 0.1652 | 0.0893 |
| GP-C | 100 % | 0.1343 | 0.0535 |
| GP-MR | 90 % | 0.1995 | 0.1364 |
| GP-MC | 100 % | 0.1083 | 0.0525 |
| GP-CR | 100 % | 0.1343 | 0.0650 |
| GP-MCR | 100 % | 0.1098 | 0.0534 |

## Graphiques

![graphique.png](graphique.png)
