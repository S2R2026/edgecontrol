# GC-04 — GP sous pannes : configuration de référence

- **Domaine / cas** : Article — GP + checkpointing / pannes
- **But** : Mesurer le bénéfice principal annoncé par l'article : réduction du temps CVM et des évaluations recalculées, sur des runs appariés (sans checkpoint, Young, une sauvegarde par génération).
- **Mesures** : temps CVM, évaluations recalculées, travail perdu, gains appariés, distribution, loi identique
- **Origine** : article (abstract : 56,73 % et 92,34 %)
- **Profil** : complet · durée 780.8 s · 2026-12-12T07:56:34
- **Verdict** : OK

**Résultat clé** : Young : temps 24.8 ± 11.6 %, recalculs 72.9 ± 28.9 % ; par génération : temps -15.8 ± 12.2 % (300 runs)

Temps sans panne : 11.92 ± 0.74 s.

| Stratégie | Temps CVM ± IC95 (s) | Gain temps | Éval. recalculées | Gain recalculs | Plus lent que « aucun » | Loi identique |
|---|---|---|---|---|---|---|
| aucun | 21.20 ± 3.16 | — | 559 ± 175 | — | — | 300/300 |
| young | 15.94 ± 1.19 | 24.8 ± 11.6 % | 152 ± 35 | 72.9 ± 28.9 % | 79 % des runs | 300/300 |
| génération | 24.56 ± 1.82 | -15.8 ± 12.2 % | 91 ± 32 | 83.8 ± 31.2 % | 81 % des runs | 300/300 |

Valeurs annoncées dans l'abstract actuel : 56,73 % (temps) et 92,34 % (recalculs), sur 12 runs.

## Graphiques

![runs_apparies.png](runs_apparies.png)
![moyennes.png](moyennes.png)
