# GC-08 — GP sous pannes : coût de sauvegarde

- **Domaine / cas** : Article — GP + checkpointing / pannes
- **But** : Situer le seuil de coût de sauvegarde au-delà duquel checkpointer GP n'est plus rentable.
- **Mesures** : temps CVM, sauvegardes interrompues, gains
- **Origine** : nouveau
- **Profil** : complet · durée 1949.5 s · 2026-12-12T12:13:57
- **Verdict** : OK

**Résultat clé** : gain en temps (Young) : φc=0.1 s → 33.2 ± 12.6 % ; φc=0.5 s → 24.8 ± 11.6 % ; φc=2.0 s → 10.2 ± 10.6 % ; φc=5.0 s → -6.6 ± 10.2 %

| φc (s) | Stratégie | Temps CVM ± IC95 (s) | Gain temps | Éval. recalculées | Gain recalculs | Plus lent que « aucun » | Loi identique |
|---|---|---|---|---|---|---|---|
| 0.1 | aucun | 21.20 ± 3.16 | — | 559 ± 175 | — | — | 300/300 |
| 0.1 | young | 14.15 ± 0.94 | 33.2 ± 12.6 % | 76 ± 21 | 86.4 ± 30.8 % | 71 % des runs | 300/300 |
| 0.5 | aucun | 21.20 ± 3.16 | — | 559 ± 175 | — | — | 300/300 |
| 0.5 | young | 15.94 ± 1.19 | 24.8 ± 11.6 % | 152 ± 35 | 72.9 ± 28.9 % | 79 % des runs | 300/300 |
| 2.0 | aucun | 21.20 ± 3.16 | — | 559 ± 175 | — | — | 300/300 |
| 2.0 | young | 19.03 ± 1.87 | 10.2 ± 10.6 % | 322 ± 77 | 42.4 ± 26.3 % | 42 % des runs | 300/300 |
| 5.0 | aucun | 21.20 ± 3.16 | — | 559 ± 175 | — | — | 300/300 |
| 5.0 | young | 22.61 ± 2.74 | -6.6 ± 10.2 % | 547 ± 128 | 2.2 ± 24.3 % | 23 % des runs | 300/300 |

## Graphiques

![balayage.png](balayage.png)
