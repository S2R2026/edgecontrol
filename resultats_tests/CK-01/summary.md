# CK-01 — Coût du checkpointing sans panne

- **Domaine / cas** : Article — checkpointing (tâche générique) / normal
- **But** : Chiffrer le prix des sauvegardes quand aucune panne ne survient, selon l'intervalle et le coût de sauvegarde φc.
- **Mesures** : temps total, nombre de checkpoints, surcoût (%)
- **Origine** : nouveau
- **Profil** : complet · durée 0.0 s · 2026-12-12T07:29:39
- **Verdict** : OK

**Résultat clé** : sans panne, φc = 0,5 et I = 5 s coûtent 8.3 % ; pire cas 400 % (φc = 5.0, I = 1.0 s)

| φc (s) | I (s) | Checkpoints | Temps (s) | Surcoût (%) |
|---|---|---|---|---|
| 0.1 | 1.0 | 29 | 32.9 | 9.7 |
| 0.1 | 2.0 | 14 | 31.4 | 4.7 |
| 0.1 | 5.0 | 5 | 30.5 | 1.7 |
| 0.1 | 10.0 | 2 | 30.2 | 0.7 |
| 0.1 | 15.0 | 1 | 30.1 | 0.3 |
| 0.5 | 1.0 | 29 | 44.5 | 48.3 |
| 0.5 | 2.0 | 14 | 37.0 | 23.3 |
| 0.5 | 5.0 | 5 | 32.5 | 8.3 |
| 0.5 | 10.0 | 2 | 31.0 | 3.3 |
| 0.5 | 15.0 | 1 | 30.5 | 1.7 |
| 1.0 | 1.0 | 28 | 58.0 | 93.3 |
| 1.0 | 2.0 | 14 | 44.0 | 46.7 |
| 1.0 | 5.0 | 5 | 35.0 | 16.7 |
| 1.0 | 10.0 | 2 | 32.0 | 6.7 |
| 1.0 | 15.0 | 1 | 31.0 | 3.3 |
| 2.0 | 1.0 | 27 | 84.0 | 180.0 |
| 2.0 | 2.0 | 13 | 56.0 | 86.7 |
| 2.0 | 5.0 | 5 | 40.0 | 33.3 |
| 2.0 | 10.0 | 2 | 34.0 | 13.3 |
| 2.0 | 15.0 | 1 | 32.0 | 6.7 |
| 5.0 | 1.0 | 24 | 150.0 | 400.0 |
| 5.0 | 2.0 | 12 | 90.0 | 200.0 |
| 5.0 | 5.0 | 4 | 50.0 | 66.7 |
| 5.0 | 10.0 | 2 | 40.0 | 33.3 |
| 5.0 | 15.0 | 1 | 35.0 | 16.7 |

## Graphiques

![surcout_sans_panne.png](surcout_sans_panne.png)
