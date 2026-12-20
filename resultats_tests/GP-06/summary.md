# GP-06 — Comparaison équitable GP / PID

- **Domaine / cas** : Article — GP (génération des lois) / normal
- **But** : Rendre la comparaison défendable : saturer les PID dans la plage de la loi GP, filtrer leur dérivée, et initialiser GP avec la loi PID-DE pour voir si GP peut l'améliorer.
- **Mesures** : θ, IAE, dépassement, erreur finale, énergie ; chatter et énergie sous bruit 0,1
- **Origine** : nouveau
- **Profil** : complet · durée 46.3 s · 2026-12-12T07:28:05
- **Verdict** : OK

**Résultat clé** : θ : GP initialisé avec PID-DE 0.0779 ± 0.0000 (≤ PID-DE pour 30/30 graines) ; chatter sous bruit : PID-DE 267 → 40 (saturé + filtré), GP 7

Saturation ±3.72 : borne de la loi GP (21). Dérivée filtrée : passe-bas du 1er ordre, constante de temps 0.1 s. Les PID saturés sont ré-optimisés par évolution différentielle dans ces conditions. Bruit de mesure 0,1 : moyenne sur 20 graines.

| Loi | θ | IAE | Dépassement (%) | Erreur finale | Énergie | Chatter (bruit 0,1) | Énergie (bruit 0,1) |
|---|---|---|---|---|---|---|---|
| PID-DE (article, non saturé) | 0.0779 ± 0.0000 | 0.67 ± 0.00 | 0.36 ± 0.00 | 0.0049 ± 0.0000 | 43.75 ± 0.00 | 267.19 ± 0.00 | 1092.38 ± 0.00 |
| PID-DE saturé ±3.72 | 0.0821 ± 0.0000 | 0.79 ± 0.00 | 0.80 ± 0.05 | 0.0070 ± 0.0001 | 38.83 ± 0.01 | 72.45 ± 0.02 | 113.99 ± 0.04 |
| PID-DE saturé ±3.72 + dérivée filtrée | 0.0826 ± 0.0000 | 0.70 ± 0.00 | 1.37 ± 0.10 | 0.0011 ± 0.0000 | 39.48 ± 0.02 | 40.17 ± 0.04 | 69.73 ± 0.09 |
| GP | 0.1191 ± 0.0131 | 1.93 ± 0.28 | 14.73 ± 5.00 | 0.1170 ± 0.0325 | 31.50 ± 2.53 | 7.37 ± 3.53 | 45.82 ± 27.41 |
| GP initialisé avec PID-DE | 0.0779 ± 0.0000 | 0.67 ± 0.00 | 0.36 ± 0.00 | 0.0049 ± 0.0000 | 43.75 ± 0.00 | 267.19 ± 0.00 | 1092.38 ± 0.00 |

## Graphiques

![variantes.png](variantes.png)
