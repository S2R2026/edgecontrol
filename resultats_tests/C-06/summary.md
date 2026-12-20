# C-06 — Généralité sur d'autres procédés

- **Domaine / cas** : Robustesse des lois produites / robustesse
- **But** : Vérifier que les constats valent pour d'autres procédés : moteur à courant continu, procédé instable, réservoir non linéaire (GP et variantes seules, sans base de cas pour ces procédés).
- **Mesures** : θ, IAE, dépassement, énergie, divergences
- **Origine** : 3 procédés × GP, GP-M, GP-R, GP-MR × 10 graines
- **Profil** : complet · durée 91.8 s · 2026-12-12T13:02:57
- **Verdict** : À DISCUTER

**Résultat clé** : meilleure configuration par procédé : Moteur à courant continu GP-M, Procédé instable GP-MR, Réservoir non linéaire GP-R

GP et variantes M, R, MR sur trois autres procédés (10 graines ; la base de cas ne contient que des masse-ressort, C n'est donc pas évalué ici).

| Procédé | GP | GP-M | GP-R | GP-MR | Classement |
|---|---|---|---|---|---|
| Moteur à courant continu | 0.0283 | 0.0232 | 0.0287 | 0.0296 | GP-M < GP < GP-R < GP-MR |
| Procédé instable | 0.0093 | 0.0082 | 0.0087 | 0.0082 | GP-MR < GP-M < GP-R < GP |
| Réservoir non linéaire | 0.0142 | 0.0133 | 0.0117 | 0.0133 | GP-R < GP-M < GP-MR < GP |

## Graphiques

![graphique.png](graphique.png)
