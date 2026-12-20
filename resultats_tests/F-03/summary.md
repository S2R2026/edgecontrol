# F-03 — Synthèse multicritère et choix de la solution

- **Domaine / cas** : Coût, comparaison statistique et choix / décision
- **But** : Choisir la solution à retenir : score multicritère pondéré (qualité, fiabilité, robustesse, ré-optimisation, coût) sous contraintes éliminatoires (reprise exacte E-01, stabilité C-05, surcoût F-01).
- **Mesures** : score par critère et global, classement, solution retenue et justification
- **Origine** : poids : qualité 0,30 ; ré-optimisation 0,25 ; fiabilité 0,15 ; robustesse 0,15 ; coût 0,15
- **Profil** : complet · durée 0.0 s · 2026-12-12T15:29:23
- **Verdict** : DÉCISION

**Résultat clé** : solution retenue : GP-CR — GP-CR obtient le meilleur score parmi les variantes admissibles (0.97).

Score de chaque critère normalisé entre 0 (moins bonne configuration) et 1 (meilleure), puis pondéré : qualité 0.30, ré-optimisation 0.25, fiabilité 0.15, robustesse 0.15, coût 0.15. Admissible : reprise exacte (E-01), part de lois stables au moins celle de GP − 5 points (C-05), coût ≤ ×2 GP (F-01), pas moins robuste au bruit et au moins un gain significatif (F-02). La solution retenue est la variante admissible de meilleur score, GP standard sinon.

| Configuration | qualité | ré-optimisation | fiabilité | robustesse | coût | Score | Admissible / motif |
|---|---|---|---|---|---|---|---|
| GP-CR | 1.00 | 1.00 | 0.96 | 0.93 | 0.90 | 0.968 | admissible |
| GP-C | 0.92 | 0.38 | 0.91 | 1.00 | 0.98 | 0.806 | admissible |
| GP-MC | 0.85 | 0.52 | 1.00 | 0.88 | 0.64 | 0.763 | admissible |
| GP-MCR | 0.87 | 0.83 | 1.00 | 0.76 | 0.00 | 0.733 | coût > ×2 (F-01) |
| GP | 0.49 | 0.29 | 0.72 | 0.97 | 0.96 | 0.616 | admissible |
| GP-R | 0.56 | 0.36 | 0.59 | 0.79 | 1.00 | 0.613 | aucun gain significatif (F-02) |
| GP-M | 0.63 | 0.12 | 0.76 | 0.86 | 0.51 | 0.536 | aucun gain significatif (F-02) |
| GP-MR | 0.00 | 0.00 | 0.00 | 0.00 | 0.96 | 0.144 | moins de lois stables (C-05); aucun gain significatif (F-02) |

**Décision** : GP-CR obtient le meilleur score parmi les variantes admissibles (0.97).

## Graphiques

![graphique.png](graphique.png)
