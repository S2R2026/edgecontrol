# GP-10 — Panne de CVM pendant l'exploitation de la loi

- **Domaine / cas** : Article — GP (génération des lois) / pannes
- **But** : Mesurer ce que devient le plant quand la CVM qui applique la loi tombe (le checkpoint protège le calcul, pas la commande) : transitoire ou régime établi, actionneur qui maintient σ ou passe à σ = 0.
- **Mesures** : dérive pendant la panne, temps de récupération, IAE après la panne, divergences
- **Origine** : nouveau
- **Profil** : complet · durée 5.8 s · 2026-12-12T07:29:33
- **Verdict** : OK

**Résultat clé** : panne de 5 s en régime établi (maintien) : dérive GP 0.178 ± 0.061, PID-DE 0.005 ± 0.001

| Loi | Phase | Mode | Durée (s) | failure_drift | recovery_time | iae_after |
|---|---|---|---|---|---|---|
| GP | transitoire | hold | 0.5 | 0.366 ± 0.053 | 18.525 ± 3.208 | 2.834 ± 0.692 |
| GP | transitoire | hold | 1.0 | 0.406 ± 0.058 | 17.743 ± 3.172 | 4.399 ± 3.326 |
| GP | transitoire | hold | 2.0 | 0.703 ± 0.127 | 17.672 ± 2.824 | 4.126 ± 1.563 |
| GP | transitoire | hold | 5.0 | 1.073 ± 0.116 | 14.978 ± 2.651 | 2.325 ± 0.585 |
| GP | transitoire | zero | 0.5 | 0.353 ± 0.057 | 18.467 ± 3.253 | 2.744 ± 0.705 |
| GP | transitoire | zero | 1.0 | 0.399 ± 0.051 | 18.407 ± 3.001 | 4.367 ± 2.539 |
| GP | transitoire | zero | 2.0 | 1.360 ± 0.052 | 18.507 ± 2.523 | 18.384 ± 19.239 |
| GP | transitoire | zero | 5.0 | 1.692 ± 0.069 | 15.128 ± 2.507 | 2.571 ± 0.572 |
| GP | régime établi | hold | 0.5 | 0.125 ± 0.034 | 11.117 ± 2.232 | 1.735 ± 0.457 |
| GP | régime établi | hold | 1.0 | 0.139 ± 0.038 | 10.663 ± 2.143 | 1.646 ± 0.432 |
| GP | régime établi | hold | 2.0 | 0.169 ± 0.057 | 9.967 ± 2.001 | 1.656 ± 0.421 |
| GP | régime établi | hold | 5.0 | 0.178 ± 0.061 | 7.635 ± 1.534 | 1.152 ± 0.309 |
| GP | régime établi | zero | 0.5 | 0.294 ± 0.029 | 11.827 ± 1.732 | 3.517 ± 1.932 |
| GP | régime établi | zero | 1.0 | 0.777 ± 0.024 | 11.858 ± 1.464 | 6.711 ± 3.414 |
| GP | régime établi | zero | 2.0 | 1.660 ± 0.025 | 11.622 ± 1.089 | 10.764 ± 10.068 |
| GP | régime établi | zero | 5.0 | 1.710 ± 0.024 | 8.468 ± 1.057 | 1.790 ± 0.312 |
| PID-DE | transitoire | hold | 0.5 | 0.099 ± 0.003 | 0.902 ± 0.016 | 0.200 ± 0.013 |
| PID-DE | transitoire | hold | 1.0 | 0.528 ± 0.007 | 2.050 ± 0.050 | 0.559 ± 0.015 |
| PID-DE | transitoire | hold | 2.0 | 1.497 ± 0.016 | 7.538 ± 0.043 | 2.110 ± 0.030 |
| PID-DE | transitoire | hold | 5.0 | 1.603 ± 0.016 | 10.287 ± 0.139 | 4.015 ± 0.046 |
| PID-DE | transitoire | zero | 0.5 | 0.122 ± 0.004 | 0.883 ± 0.013 | 0.197 ± 0.012 |
| PID-DE | transitoire | zero | 1.0 | 0.611 ± 0.005 | 2.403 ± 0.084 | 0.671 ± 0.008 |
| PID-DE | transitoire | zero | 2.0 | 1.687 ± 0.004 | 7.980 ± 0.095 | 2.415 ± 0.010 |
| PID-DE | transitoire | zero | 5.0 | 1.797 ± 0.003 | 10.668 ± 0.183 | 4.542 ± 0.013 |
| PID-DE | régime établi | hold | 0.5 | 0.004 ± 0.001 | 0.000 ± 0.000 | 0.012 ± 0.002 |
| PID-DE | régime établi | hold | 1.0 | 0.004 ± 0.001 | 0.000 ± 0.000 | 0.010 ± 0.002 |
| PID-DE | régime établi | hold | 2.0 | 0.004 ± 0.001 | 0.000 ± 0.000 | 0.006 ± 0.002 |
| PID-DE | régime établi | hold | 5.0 | 0.005 ± 0.001 | 0.000 ± 0.000 | 0.010 ± 0.000 |
| PID-DE | régime établi | zero | 0.5 | 0.214 ± 0.000 | 1.837 ± 0.031 | 0.339 ± 0.003 |
| PID-DE | régime établi | zero | 1.0 | 0.764 ± 0.000 | 4.897 ± 0.021 | 1.018 ± 0.005 |
| PID-DE | régime établi | zero | 2.0 | 1.748 ± 0.000 | 8.592 ± 0.130 | 2.764 ± 0.008 |
| PID-DE | régime établi | zero | 5.0 | 1.797 ± 0.000 | 10.000 ± 0.000 | 4.649 ± 0.022 |
| PID article | transitoire | hold | 0.5 | 0.092 ± 0.000 | 1.050 ± 0.000 | 0.286 ± 0.000 |
| PID article | transitoire | hold | 1.0 | 0.686 ± 0.000 | 2.000 ± 0.000 | 0.807 ± 0.000 |
| PID article | transitoire | hold | 2.0 | 2.085 ± 0.000 | 7.900 ± 0.000 | 2.927 ± 0.000 |
| PID article | transitoire | hold | 5.0 | 2.232 ± 0.000 | 10.700 ± 0.000 | 5.395 ± 0.000 |
| PID article | transitoire | zero | 0.5 | 0.095 ± 0.000 | 1.200 ± 0.000 | 0.287 ± 0.000 |
| PID article | transitoire | zero | 1.0 | 0.534 ± 0.000 | 1.900 ± 0.000 | 0.605 ± 0.000 |
| PID article | transitoire | zero | 2.0 | 1.736 ± 0.000 | 7.200 ± 0.000 | 2.365 ± 0.000 |
| PID article | transitoire | zero | 5.0 | 1.876 ± 0.000 | 10.100 ± 0.000 | 4.425 ± 0.000 |
| PID article | régime établi | hold | 0.5 | 0.005 ± 0.000 | 0.000 ± 0.000 | 0.012 ± 0.000 |
| PID article | régime établi | hold | 1.0 | 0.005 ± 0.000 | 0.000 ± 0.000 | 0.010 ± 0.000 |
| PID article | régime établi | hold | 2.0 | 0.005 ± 0.000 | 0.000 ± 0.000 | 0.006 ± 0.000 |
| PID article | régime établi | hold | 5.0 | 0.006 ± 0.000 | 0.000 ± 0.000 | 0.013 ± 0.000 |
| PID article | régime établi | zero | 0.5 | 0.214 ± 0.000 | 1.900 ± 0.000 | 0.379 ± 0.000 |
| PID article | régime établi | zero | 1.0 | 0.764 ± 0.000 | 4.350 ± 0.000 | 1.069 ± 0.000 |
| PID article | régime établi | zero | 2.0 | 1.747 ± 0.000 | 8.050 ± 0.000 | 2.793 ± 0.000 |
| PID article | régime établi | zero | 5.0 | 1.796 ± 0.000 | 10.000 ± 0.000 | 4.697 ± 0.000 |
| PID-DE article | transitoire | hold | 0.5 | 0.096 ± 0.000 | 0.900 ± 0.000 | 0.194 ± 0.000 |
| PID-DE article | transitoire | hold | 1.0 | 0.525 ± 0.000 | 2.100 ± 0.000 | 0.565 ± 0.000 |
| PID-DE article | transitoire | hold | 2.0 | 1.500 ± 0.000 | 7.500 ± 0.000 | 2.120 ± 0.000 |
| PID-DE article | transitoire | hold | 5.0 | 1.609 ± 0.000 | 10.200 ± 0.000 | 4.033 ± 0.000 |
| PID-DE article | transitoire | zero | 0.5 | 0.119 ± 0.000 | 0.900 ± 0.000 | 0.190 ± 0.000 |
| PID-DE article | transitoire | zero | 1.0 | 0.606 ± 0.000 | 2.400 ± 0.000 | 0.673 ± 0.000 |
| PID-DE article | transitoire | zero | 2.0 | 1.685 ± 0.000 | 7.900 ± 0.000 | 2.418 ± 0.000 |
| PID-DE article | transitoire | zero | 5.0 | 1.797 ± 0.000 | 10.550 ± 0.000 | 4.546 ± 0.000 |
| PID-DE article | régime établi | hold | 0.5 | 0.004 ± 0.000 | 0.000 ± 0.000 | 0.010 ± 0.000 |
| PID-DE article | régime établi | hold | 1.0 | 0.004 ± 0.000 | 0.000 ± 0.000 | 0.009 ± 0.000 |
| PID-DE article | régime établi | hold | 2.0 | 0.004 ± 0.000 | 0.000 ± 0.000 | 0.005 ± 0.000 |
| PID-DE article | régime établi | hold | 5.0 | 0.005 ± 0.000 | 0.000 ± 0.000 | 0.010 ± 0.000 |
| PID-DE article | régime établi | zero | 0.5 | 0.214 ± 0.000 | 1.850 ± 0.000 | 0.341 ± 0.000 |
| PID-DE article | régime établi | zero | 1.0 | 0.764 ± 0.000 | 4.900 ± 0.000 | 1.023 ± 0.000 |
| PID-DE article | régime établi | zero | 2.0 | 1.748 ± 0.000 | 8.500 ± 0.000 | 2.771 ± 0.000 |
| PID-DE article | régime établi | zero | 5.0 | 1.797 ± 0.000 | 10.000 ± 0.000 | 4.662 ± 0.000 |
| GP article (21) | transitoire | hold | 0.5 | 0.191 ± 0.000 | 2.750 ± 0.000 | 1.190 ± 0.000 |
| GP article (21) | transitoire | hold | 1.0 | 0.191 ± 0.000 | 2.300 ± 0.000 | 1.128 ± 0.000 |
| GP article (21) | transitoire | hold | 2.0 | 0.261 ± 0.000 | 4.150 ± 0.000 | 1.265 ± 0.000 |
| GP article (21) | transitoire | hold | 5.0 | 0.712 ± 0.000 | 2.800 ± 0.000 | 0.854 ± 0.000 |
| GP article (21) | transitoire | zero | 0.5 | 0.191 ± 0.000 | 1.300 ± 0.000 | 1.144 ± 0.000 |
| GP article (21) | transitoire | zero | 1.0 | 0.354 ± 0.000 | 4.750 ± 0.000 | 1.729 ± 0.000 |
| GP article (21) | transitoire | zero | 2.0 | 1.450 ± 0.000 | 22.000 ± 0.000 | 26.787 ± 0.000 |
| GP article (21) | transitoire | zero | 5.0 | 1.749 ± 0.000 | 4.050 ± 0.000 | 1.133 ± 0.000 |
| GP article (21) | régime établi | hold | 0.5 | 0.047 ± 0.000 | 0.000 ± 0.000 | 0.679 ± 0.000 |
| GP article (21) | régime établi | hold | 1.0 | 0.047 ± 0.000 | 0.000 ± 0.000 | 0.656 ± 0.000 |
| GP article (21) | régime établi | hold | 2.0 | 0.047 ± 0.000 | 0.000 ± 0.000 | 0.609 ± 0.000 |
| GP article (21) | régime établi | hold | 5.0 | 0.047 ± 0.000 | 0.000 ± 0.000 | 0.468 ± 0.000 |
| GP article (21) | régime établi | zero | 0.5 | 0.248 ± 0.000 | 4.300 ± 0.000 | 1.013 ± 0.000 |
| GP article (21) | régime établi | zero | 1.0 | 0.775 ± 0.000 | 7.250 ± 0.000 | 2.604 ± 0.000 |
| GP article (21) | régime établi | zero | 2.0 | 1.716 ± 0.000 | 13.000 ± 0.000 | 15.561 ± 0.000 |
| GP article (21) | régime établi | zero | 5.0 | 1.763 ± 0.000 | 4.800 ± 0.000 | 1.193 ± 0.000 |

## Graphiques

![indicateurs_panne_hold.png](indicateurs_panne_hold.png)
![indicateurs_panne_zero.png](indicateurs_panne_zero.png)
![trajectoires_panne.png](trajectoires_panne.png)
