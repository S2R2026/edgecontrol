# GC-11 — Ré-optimisation après un changement du procédé

- **Domaine / cas** : Article — GP + checkpointing / pannes
- **But** : Évaluer le scénario complet de l'article : le procédé change, l'ancienne loi se dégrade, GP ré-optimise la loi sur une CVM qui tombe en panne ; mesurer le temps jusqu'au déploiement et l'erreur de suivi cumulée, avec et sans checkpoint.
- **Mesures** : θ ancienne / nouvelle loi, temps CVM, erreur de suivi supplémentaire, gains appariés
- **Origine** : nouveau
- **Profil** : complet · durée 434.4 s · 2026-12-19T12:58:21
- **Verdict** : OK

**Résultat clé** : après un changement du procédé : temps jusqu'à la nouvelle loi 18.2 ± 9.4 %, erreur de suivi 18.1 ± 14.3 % grâce au checkpoint ; loi identique 300/300 ; 9 nouvelles lois instables à long terme

Procédé modifié : m = 1.0, k = 4.0, c = 0.3 (raideur doublée). Ancienne loi = loi GP de GP-01 apprise sur le procédé nominal ; nouvelle loi = GP relancé sur le procédé modifié, sur une CVM en panne (η = 0,05, 300 runs appariés). Erreur de suivi supplémentaire = IAE avec l'ancienne loi jusqu'au déploiement − IAE avec déploiement immédiat, sur le même horizon max(T) + 20 s pour chaque paire.

θ sur le procédé modifié : ancienne loi 0.3293 ± 0.0115 (0 divergences), nouvelle loi 0.2088 ± 0.0049 ; nouvelle loi meilleure pour 271/300 runs. Loi identique avec et sans checkpoint : 300/300.

| Stratégie | Temps jusqu'au déploiement (s) | 99ᵉ centile (s) | Éval. recalculées | Erreur de suivi supplémentaire (IAE)ᵃ | Médiane IAEᵃ | 99ᵉ centile IAEᵃ |
|---|---|---|---|---|---|---|
| aucun | 19.09 ± 2.42 | 128.8 | 439 ± 131 | 5.12 ± 0.91 | 3.35 | 37.8 |
| young | 15.62 ± 1.04 | 50.4 | 146 ± 32 | 4.19 ± 0.54 | 3.36 | 19.8 |

ᵃ Sur les 291 runs dont la nouvelle loi reste stable à long terme (200 s). 9 nouvelles lois, bonnes sur l'horizon d'optimisation de 10 s, dérivent sur 200 s : les déployer dégrade la commande, avec ou sans checkpoint.

Gains appariés du checkpoint : temps 18.2 ± 9.4 % ; évaluations recalculées 66.7 ± 27.1 % ; erreur de suivi 18.1 ± 14.3 %.

## Graphiques

![reoptimisation.png](reoptimisation.png)
