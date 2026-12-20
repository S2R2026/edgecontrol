# D-04 — Cycle complet en ligne : déclenchement, ré-optimisation, remplacement

- **Domaine / cas** : Ré-optimisation en ligne / ré-optimisation
- **But** : Évaluer de bout en bout le mécanisme de l'article par variante : détection de la dégradation (seuil sur l'erreur de suivi), ré-optimisation sur la CVM (durée = évaluations × 0,0125 s), règle de remplacement (nouvelle loi déployée seulement si meilleure et stable sur un horizon long).
- **Mesures** : temps de détection, temps jusqu'au déploiement, erreur de suivi supplémentaire, lois rejetées
- **Origine** : changement k : 2 → 4 à t = 0 ; 8 configurations × 30 runs
- **Profil** : complet · durée 234.5 s · 2026-12-19T13:21:35
- **Verdict** : OK

**Résultat clé** : erreur de suivi cumulée médiane : GP 31.22, meilleure GP-CR 28.19 ; nouvelle loi acceptée GP 29/30

Exploitation continue (consigne alternant 1 / 0 toutes les 10 s). À t = 0, k : 2 → 4. Déclenchement (éq. trigger) : coût fenêtré sur W = 200 pas > (1 + 0.2) × coût fenêtré au déploiement. Ré-optimisation : variantes sans C depuis la population stockée (article), variantes avec C depuis la base de cas (A-03 + historique du plant) ; durée = évaluations × 0.0125 s. Remplacement si θ nouvelle < θ ancienne et loi stable sur 200 s. IAE total sur un horizon commun aux configurations d'un même run ; p = Wilcoxon apparié contre GP.

| Configuration | Détection (s) | Optimisation (s) | Déploiement (s) | Nouvelle loi acceptée | IAE total médian | p |
|---|---|---|---|---|---|---|
| GP (population) | 10.0 | 10.4 | 20.4 | 29/30 | 31.22 | — |
| GP-M (population) | 10.0 | 13.0 | 23.0 | 30/30 | 31.96 | 0.422 |
| GP-R (population) | 10.0 | 10.1 | 20.4 | 29/30 | 30.94 | 0.247 |
| GP-C (cas) | 10.0 | 13.5 | 23.5 | 30/30 | 30.83 | 0.217 |
| GP-MR (population) | 10.0 | 12.5 | 22.5 | 30/30 | 32.45 | 0.355 |
| GP-MC (cas) | 10.0 | 9.2 | 19.2 | 30/30 | 30.23 | 0.376 |
| GP-CR (cas) | 10.0 | 12.1 | 22.1 | 30/30 | 28.19 | 0.00107 |
| GP-MCR (cas) | 10.0 | 14.6 | 24.6 | 30/30 | 28.93 | 0.168 |

## Graphiques

![graphique.png](graphique.png)
