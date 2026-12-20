# A-01 — Ligne de base : GP standard de l'article

- **Domaine / cas** : Référence : GP de l'article / référence
- **But** : Établir la référence de toute la campagne : GP de l'article, sans aucune modification, sur 30 graines (population 40, 50 générations), comparé au PID optimisé par évolution différentielle (PID-DE).
- **Mesures** : θ, IAE, dépassement, erreur finale, énergie ∫σ², chatter, évaluations, générations, raison d'arrêt
- **Origine** : plant masse-ressort de l'article (m = 1, k = 2, c = 0,3), graines 43 à 72, PID-DE de même budget
- **Profil** : complet · durée 30.7 s · 2026-12-19T12:58:53
- **Verdict** : OK

**Résultat clé** : GP standard : θ médian 0.1079, moyen 0.1191 ± 0.0131 ; PID-DE 0.0779 ± 0.0000 (30 graines)

GP de l'article sans modification (population 40, 50 générations, arrêt par stagnation), graines 43 à 72. Moyenne ± IC95.

| Méthode | θ | IAE | Dépassement (%) | Erreur finale | Énergie ∫σ² | Chatter | Évaluations |
|---|---|---|---|---|---|---|---|
| GP | 0.1191 ± 0.0131 | 1.93 ± 0.28 | 14.73 ± 5.00 | 0.1170 ± 0.0325 | 31.50 ± 2.53 | 1.52 ± 1.50 | 944 ± 178 |
| PID-DE | 0.0779 ± 0.0000 | 0.67 ± 0.01 | 0.45 ± 0.26 | 0.0052 ± 0.0006 | 43.88 ± 0.22 | 1.17 ± 0.02 | — |

θ* (θ médian de GP) = 0.1079 : cible utilisée par B-02, B-03 et D. Raisons d'arrêt de GP : {'stagnation (8 générations sans amélioration)': 30}.

## Graphiques

![graphique.png](graphique.png)
