# B-06 — Complexité des lois (bloat) et lisibilité

- **Domaine / cas** : Qualité et fiabilité de la recherche / qualité
- **But** : Mesurer la limite L4 : taille, profondeur et nombre de constantes des lois produites, rapportés à leur qualité ; une loi plus courte est plus facile à vérifier et à déployer.
- **Mesures** : nœuds, profondeur, constantes, θ par nœud
- **Origine** : réanalyse des lois de B-01
- **Profil** : complet · durée 0.0 s · 2026-12-12T13:00:36
- **Verdict** : OK

**Résultat clé** : taille médiane des lois : GP 10 nœuds ; aussi courtes et meilleures : GP-M, GP-C

Réanalyse des lois de B-01 (médianes par configuration).

| Configuration | Nœuds | Profondeur | Constantes | Nœuds max | θ médian |
|---|---|---|---|---|---|
| GP | 10 | 5 | 1 | 19 | 0.1079 |
| GP-M | 8 | 4 | 1 | 32 | 0.0976 |
| GP-R | 9 | 4 | 1 | 17 | 0.1087 |
| GP-C | 10 | 6 | 1 | 32 | 0.0932 |
| GP-MR | 6 | 4 | 1 | 17 | 0.1174 |
| GP-MC | 16 | 7 | 2 | 19 | 0.0900 |
| GP-CR | 14 | 6 | 1 | 26 | 0.0900 |
| GP-MCR | 16 | 7 | 2 | 18 | 0.0899 |

## Graphiques

![graphique.png](graphique.png)
