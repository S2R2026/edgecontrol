# D-02 — Proximité des cas et transfert négatif

- **Domaine / cas** : Ré-optimisation en ligne / ré-optimisation
- **But** : Mesurer comment l'intérêt de C dépend de la distance entre le nouveau procédé et les cas de la base, et détecter un éventuel transfert négatif (cas éloignés qui ralentissent la recherche).
- **Mesures** : θ final et évaluations jusqu'à la cible selon la distance du cas le plus proche
- **Origine** : procédés cibles à distance croissante de la base (×1,1 à ×3 sur k) ; GP contre GP-C
- **Profil** : complet · durée 474.5 s · 2026-12-19T13:17:40
- **Verdict** : OK

**Résultat clé** : transfert négatif significatif : aucun ; C n'apporte plus rien à partir de k × 1.1

Procédé cible k = 2 × f ; base de cas A-03 seule (sans l'historique du plant). Budget égal de 3000 évaluations, 30 runs. Rapport = θ final médian GP-C / GP. Transfert négatif = rapport > 1 avec p < 0,05.

| Procédé cible | Distance du cas le plus proche | θ GP | θ GP-C | Rapport | p | Év. jusqu'à la cible GP | Év. GP-C |
|---|---|---|---|---|---|---|---|
| k × 1.1 | 0.106 | 0.0916 | 0.0931 | 1.017 | 0.951 | 2973 | 3001 |
| k × 1.5 | 0.158 | 0.1227 | 0.1235 | 1.007 | 0.565 | 2928 | 3001 |
| k × 2.0 | 0.248 | 0.1754 | 0.1697 | 0.968 | 5.48e-06 | 2928 | 762 |
| k × 3.0 | 0.450 | 0.2887 | 0.2869 | 0.994 | 3.26e-05 | 2928 | 1145 |

## Graphiques

![graphique.png](graphique.png)
