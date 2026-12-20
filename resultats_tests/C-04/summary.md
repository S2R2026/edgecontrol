# C-04 — Sensibilité aux variations du procédé

- **Domaine / cas** : Robustesse des lois produites / robustesse
- **But** : Mesurer la dégradation d'une loi apprise sur le procédé nominal quand m, k ou c changent (motive la ré-optimisation en ligne de l'axe D).
- **Mesures** : θ, IAE, part de lois divergentes
- **Origine** : lois de B-01 ; m, k, c × {0,5 ; 0,75 ; 1,5 ; 2}
- **Profil** : complet · durée 8.6 s · 2026-12-12T13:01:16
- **Verdict** : OK

**Résultat clé** : θ relatif médian hors nominal : GP ×1.04 ; plus sensibles que GP : aucune variante

Lois de B-01 appliquées au procédé modifié (un paramètre à la fois). θ relatif = θ sur le procédé modifié / θ sur le procédé nominal, pour la même loi.

| Configuration | θ relatif médian | Part de divergences |
|---|---|---|
| GP | ×1.04 | 0.0 % |
| GP-M | ×1.08 | 0.0 % |
| GP-R | ×1.04 | 0.0 % |
| GP-C | ×1.05 | 0.0 % |
| GP-MR | ×1.11 | 0.0 % |
| GP-MC | ×1.06 | 0.0 % |
| GP-CR | ×1.02 | 0.0 % |
| GP-MCR | ×1.04 | 0.0 % |

## Graphiques

![graphique.png](graphique.png)
