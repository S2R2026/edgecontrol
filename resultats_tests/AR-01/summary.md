# AR-01 — Génération de la loi (Table 3)

- **Domaine / cas** : Article — reproduction des tables de l'article / réplication
- **But** : Rejouer la génération de la Table 3 (GP graine 43, population 40, 50 générations ; PID-DE) et comparer aux valeurs publiées.
- **Mesures** : θ GP, θ PID-DE, loi obtenue
- **Origine** : article (Table 3, éq. 21)
- **Profil** : complet · durée 4.8 s · 2026-12-12T12:40:02
- **Verdict** : ÉCART

**Résultat clé** : 1/3 valeurs de l'article reproduites à la précision publiée, 1 à moins de 1 %, 1 en écart

| Élément | Grandeur | Article | Campagne | Écart | Écart (%) | Statut |
|---|---|---|---|---|---|---|
| GP (graine 43, population 40, 50 générations) | θ | 0.0876255 | 0.111075 | 0.0234494 | 26.76 | ÉCART |
| PID-DE | θ | 0.0778892 | 0.0778895 | 3.05e-07 | 0 | PROCHE (< 1 %) |
| Loi GP (21) de l'article, rejouée | θ | 0.0876255 | 0.0876255 | 4.2e-08 | 0 | REPRODUIT |

Loi GP obtenue (graine 43) : `((2.94 / (tan((α1 - -3.76)) + α0)) - α1)` — 10 générations, stagnation (8 générations sans amélioration).

Loi PID-DE obtenue : `(((7.24 × e) + (2.76 × ∫e)) + (3.41 × ė))`.

La loi GP dépend de la version du simulateur et de la plateforme (bibliothèque mathématique) : une graine identique ne redonne pas la loi (21). La loi (21) elle-même est rejouée exactement (troisième ligne).

