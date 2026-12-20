# GP-05 — Rejet de perturbation

- **Domaine / cas** : Article — GP (génération des lois) / normal
- **But** : Mesurer la capacité de chaque loi à revenir à la consigne après un choc sur la position en régime établi (point faible attendu d'une loi sans action intégrale).
- **Mesures** : temps de retour dans la bande des 5 %, écart maximal, IAE après le choc (chocs 0,2 ; 0,5 ; 1)
- **Origine** : article (Table 5), étendu
- **Profil** : complet · durée 4.5 s · 2026-12-12T07:27:18
- **Verdict** : OK

**Résultat clé** : choc 0,5 à t = 10 s : récupération GP 12.51 ± 1.64 s, PID-DE 1.20 ± 0.01 s

| Loi | Choc | recovery_time | peak_deviation | iae_after |
|---|---|---|---|---|
| GP | 0.2 | 12.158 ± 1.889 | 0.391 ± 0.305 | 2.687 ± 1.970 |
| GP | 0.5 | 12.515 ± 1.645 | 0.704 ± 0.277 | 3.609 ± 1.989 |
| GP | 1.0 | 12.798 ± 1.441 | 1.349 ± 0.345 | 4.726 ± 1.848 |
| PID-DE | 0.2 | 0.945 ± 0.005 | 0.196 ± 0.001 | 0.087 ± 0.002 |
| PID-DE | 0.5 | 1.195 ± 0.005 | 0.496 ± 0.001 | 0.207 ± 0.001 |
| PID-DE | 1.0 | 1.502 ± 0.007 | 0.996 ± 0.001 | 0.467 ± 0.002 |
| PID article | 0.2 | 1.150 ± 0.000 | 0.195 ± 0.000 | 0.122 ± 0.000 |
| PID article | 0.5 | 2.000 ± 0.000 | 0.495 ± 0.000 | 0.298 ± 0.000 |
| PID article | 1.0 | 2.300 ± 0.000 | 0.995 ± 0.000 | 0.586 ± 0.000 |
| PID-DE article | 0.2 | 0.950 ± 0.000 | 0.196 ± 0.000 | 0.086 ± 0.000 |
| PID-DE article | 0.5 | 1.200 ± 0.000 | 0.496 ± 0.000 | 0.207 ± 0.000 |
| PID-DE article | 1.0 | 1.500 ± 0.000 | 0.996 ± 0.000 | 0.467 ± 0.000 |
| GP article (21) | 0.2 | 2.400 ± 0.000 | 0.153 ± 0.000 | 0.756 ± 0.000 |
| GP article (21) | 0.5 | 4.800 ± 0.000 | 0.453 ± 0.000 | 0.946 ± 0.000 |
| GP article (21) | 1.0 | 5.550 ± 0.000 | 0.953 ± 0.000 | 1.576 ± 0.000 |

## Graphiques

![indicateurs.png](indicateurs.png)
