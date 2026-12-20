# D-03 — Taille de la base de cas

- **Domaine / cas** : Ré-optimisation en ligne / ré-optimisation
- **But** : Mesurer le gain de C selon le nombre de cas disponibles (base qui se remplit au fil de l'exploitation).
- **Mesures** : θ final et évaluations jusqu'à la cible pour 0, 1, 3, 5, 10, 20 cas
- **Origine** : sous-bases de A-03 ; GP-C
- **Profil** : complet · durée 348.8 s · 2026-12-12T13:29:21
- **Verdict** : OK

**Résultat clé** : θ final médian : 0 cas 0.1754 → 20 cas 0.1697 ; évaluations jusqu'à la cible 2928 → 762

Procédé k = 4 ; sous-bases tirées de A-03 (ordre aléatoire fixe) ; 0 cas = GP à froid. Cible = θ final médian à 0 cas (0.1754).

| Cas dans la base | Distance du plus proche | θ final médian | Évaluations jusqu'à la cible |
|---|---|---|---|
| 0 | — | 0.1754 | 2928 |
| 1 | 0.478 | 0.1707 | 1415 |
| 3 | 0.308 | 0.1705 | 1280 |
| 5 | 0.248 | 0.1723 | 1955 |
| 10 | 0.248 | 0.1735 | 2180 |
| 20 | 0.248 | 0.1697 | 762 |

## Graphiques

![graphique.png](graphique.png)
