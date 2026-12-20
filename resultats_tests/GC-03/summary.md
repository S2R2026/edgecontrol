# GC-03 — Exactitude de la reprise de GP

- **Domaine / cas** : Article — GP + checkpointing / validation
- **But** : Prouver qu'après rollbacks et redémarrages, sous pannes fréquentes, GP retrouve exactement la loi et le θ de l'exécution sans panne.
- **Mesures** : loi et θ identiques, cohérence du comptage des évaluations (verdict)
- **Origine** : nouveau (abstract de l'article)
- **Profil** : complet · durée 558.8 s · 2026-12-12T07:43:33
- **Verdict** : RÉUSSI

**Résultat clé** : loi identique 180/180, θ identique 180/180, 861 rollbacks et 1796 redémarrages exercés

| Contrôle | Résultat |
|---|---|
| Exécutions (η = 0,2, p ∈ {1 ; 0,5}) | 180 |
| Rollbacks / redémarrages exercés | 861 / 1796 |
| Loi finale identique à la référence sans panne | 180/180 |
| θ final identique | 180/180 |
| total = utiles + recalculées | 180/180 |

