# CK-07 — Pannes pendant la sauvegarde

- **Domaine / cas** : Article — checkpointing (tâche générique) / pannes
- **But** : Mesurer la part des sauvegardes perdues quand la CVM tombe pendant l'écriture du checkpoint.
- **Mesures** : sauvegardes interrompues par run, part des sauvegardes perdues, temps moyen
- **Origine** : nouveau
- **Profil** : complet · durée 6.4 s · 2026-12-12T07:30:31
- **Verdict** : OK

**Résultat clé** : jusqu'à 62 % des sauvegardes perdues (η = 0.1, φc = 10.0 s)

| η | φc (s) | Temps ± IC95 (s) | Gain (%) | Sauvegardes réussies | Sauvegardes interrompues | Part perdue (%) |
|---|---|---|---|---|---|---|
| 0.02 | 0.5 | 35.69 ± 0.43 | 15.2 ± 2.5 | 3.1 | 0.037 | 1.18 |
| 0.02 | 1 | 37.20 ± 0.51 | 11.6 ± 2.5 | 2.07 | 0.047 | 2.22 |
| 0.02 | 2 | 39.73 ± 0.76 | 5.6 ± 2.2 | 1.04 | 0.039 | 3.62 |
| 0.02 | 5 | 46.60 ± 1.08 | -10.7 ± 1.6 | 1.02 | 0.115 | 10.2 |
| 0.02 | 10 | 42.09 ± 1.18 | 0.0 ± 0.0 | 0 | 0 | 0 |
| 0.05 | 0.5 | 42.37 ± 0.78 | 44.1 ± 4.3 | 6.55 | 0.159 | 2.37 |
| 0.05 | 1 | 46.33 ± 0.92 | 38.9 ± 4.2 | 4.35 | 0.217 | 4.75 |
| 0.05 | 2 | 54.62 ± 1.32 | 28.0 ± 4.2 | 3.28 | 0.365 | 10 |
| 0.05 | 5 | 65.29 ± 2.01 | 13.9 ± 4.0 | 1.11 | 0.342 | 23.6 |
| 0.05 | 10 | 75.82 ± 3.23 | 0.0 ± 0.0 | 0 | 0 | 0 |
| 0.1 | 0.5 | 54.45 ± 1.41 | 75.5 ± 5.6 | 9.77 | 0.514 | 5 |
| 0.1 | 1 | 64.01 ± 1.90 | 71.2 ± 5.6 | 7.56 | 0.778 | 9.33 |
| 0.1 | 2 | 81.29 ± 2.70 | 63.4 ± 5.6 | 5.17 | 1.17 | 18.4 |
| 0.1 | 5 | 123.81 ± 4.83 | 44.3 ± 5.5 | 2.72 | 1.66 | 37.9 |
| 0.1 | 10 | 208.07 ± 10.03 | 6.4 ± 5.7 | 1.39 | 2.26 | 61.9 |

## Graphiques

![sauvegardes_interrompues.png](sauvegardes_interrompues.png)
