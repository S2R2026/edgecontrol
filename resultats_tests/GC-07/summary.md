# GC-07 — GP sous pannes : restaurations échouées

- **Domaine / cas** : Article — GP + checkpointing / pannes
- **But** : Mesurer pour GP l'effet d'une restauration non fiable et vérifier la correction de la reprise dans ce cas.
- **Mesures** : temps CVM, restaurations échouées, gains
- **Origine** : nouveau
- **Profil** : complet · durée 1942.5 s · 2026-12-12T11:41:26
- **Verdict** : OK

**Résultat clé** : gain en temps (Young) : p=0.0 → -13.4 ± 12.2 % ; p=0.5 → 9.4 ± 12.8 % ; p=0.9 → 24.8 ± 11.6 % ; p=1.0 → 27.1 ± 11.8 %

| p | Stratégie | Temps CVM ± IC95 (s) | Gain temps | Éval. recalculées | Gain recalculs | Plus lent que « aucun » | Loi identique |
|---|---|---|---|---|---|---|---|
| 0.0 | aucun | 21.20 ± 3.16 | — | 559 ± 175 | — | — | 300/300 |
| 0.0 | young | 24.04 ± 3.78 | -13.4 ± 12.2 % | 632 ± 198 | -13.0 ± 28.5 % | 88 % des runs | 300/300 |
| 0.5 | aucun | 21.20 ± 3.16 | — | 559 ± 175 | — | — | 300/300 |
| 0.5 | young | 19.21 ± 2.49 | 9.4 ± 12.8 % | 342 ± 123 | 38.9 ± 30.8 % | 87 % des runs | 300/300 |
| 0.9 | aucun | 21.20 ± 3.16 | — | 559 ± 175 | — | — | 300/300 |
| 0.9 | young | 15.94 ± 1.19 | 24.8 ± 11.6 % | 152 ± 35 | 72.9 ± 28.9 % | 79 % des runs | 300/300 |
| 1.0 | aucun | 21.20 ± 3.16 | — | 559 ± 175 | — | — | 300/300 |
| 1.0 | young | 15.47 ± 1.05 | 27.1 ± 11.8 % | 122 ± 23 | 78.1 ± 29.2 % | 76 % des runs | 300/300 |

## Graphiques

![balayage.png](balayage.png)
