# GP-08 — Effet du retard réseau de l'edge

- **Domaine / cas** : Article — GP (génération des lois) / normal
- **But** : Mesurer la tolérance de chaque loi au retard aller-retour entre le plant et le serveur edge (0 à 400 ms), qui s'ajoute à la boucle de commande à distance.
- **Mesures** : θ, IAE, dépassement, chatter, divergences selon le retard
- **Origine** : nouveau
- **Profil** : complet · durée 4.5 s · 2026-12-12T07:28:17
- **Verdict** : OK

**Résultat clé** : retard 200 ms : IAE GP 3.86 ± 2.04, PID-DE 9.95 ± 1.37 ; instables à 400 ms : GP 4/30, PID-DE 30/30

Retard aller-retour entre le plant et la CVM (pas de 0,05 s), simulation de 15 s. Une loi est comptée instable si la simulation diverge ou si l'IAE dépasse 50.

| Loi | Retard (ms) | θ | IAE | Dépassement (%) | Chatter | Instables |
|---|---|---|---|---|---|---|
| GP | 0 | 0.0978 ± 0.0117 | 2.51 ± 0.43 | 14.73 ± 5.00 | 1.38 ± 1.49 | 0 |
| GP | 50 | 0.2610 ± 0.3153 | 3.27 ± 1.57 | 23.67 ± 16.97 | 2.90 ± 3.27 | 0 |
| GP | 100 | 0.2162 ± 0.2174 | 3.20 ± 1.14 | 23.40 ± 13.41 | 3.98 ± 6.08 | 0 |
| GP | 200 | 0.3898 ± 0.5264 | 3.86 ± 2.04 | 32.75 ± 23.64 | 4.06 ± 4.99 | 0 |
| GP | 400 | 1.1882 ± 0.6576 | 8.25 ± 3.04 | 98.40 ± 59.42 | 15.55 ± 9.86 | 4 |
| PID-DE | 0 | 0.0652 ± 0.0000 | 0.68 ± 0.01 | 0.45 ± 0.26 | 0.78 ± 0.01 | 0 |
| PID-DE | 50 | 0.0698 ± 0.0001 | 0.69 ± 0.01 | 2.12 ± 0.42 | 0.98 ± 0.02 | 0 |
| PID-DE | 100 | 0.0783 ± 0.0004 | 0.75 ± 0.01 | 10.41 ± 0.66 | 1.51 ± 0.03 | 0 |
| PID-DE | 200 | 2.5685 ± 1.0102 | 9.95 ± 1.37 | 153.05 ± 29.17 | 44.36 ± 5.78 | 0 |
| PID-DE | 400 | — | — | — | — | 30 |
| PID article | 0 | 0.0661 ± 0.0000 | 0.79 ± 0.00 | 9.39 ± 0.00 | 0.78 ± 0.00 | 0 |
| PID article | 50 | 0.0712 ± 0.0000 | 0.84 ± 0.00 | 14.65 ± 0.00 | 0.98 ± 0.00 | 0 |
| PID article | 100 | 0.0803 ± 0.0000 | 0.94 ± 0.00 | 24.46 ± 0.00 | 1.43 ± 0.00 | 0 |
| PID article | 200 | 0.4542 ± 0.0000 | 5.96 ± 0.00 | 61.28 ± 0.00 | 14.74 ± 0.00 | 0 |
| PID article | 400 | — | — | — | — | 1 |
| PID-DE article | 0 | 0.0652 ± 0.0000 | 0.68 ± 0.00 | 0.36 ± 0.00 | 0.77 ± 0.00 | 0 |
| PID-DE article | 50 | 0.0698 ± 0.0000 | 0.69 ± 0.00 | 2.06 ± 0.00 | 0.97 ± 0.00 | 0 |
| PID-DE article | 100 | 0.0780 ± 0.0000 | 0.74 ± 0.00 | 10.29 ± 0.00 | 1.48 ± 0.00 | 0 |
| PID-DE article | 200 | 1.6175 ± 0.0000 | 8.68 ± 0.00 | 125.67 ± 0.00 | 38.86 ± 0.00 | 0 |
| PID-DE article | 400 | — | — | — | — | 1 |
| GP article (21) | 0 | 0.0713 ± 0.0000 | 1.41 ± 0.00 | 16.30 ± 0.00 | 0.54 ± 0.00 | 0 |
| GP article (21) | 50 | 0.0740 ± 0.0000 | 1.44 ± 0.00 | 18.72 ± 0.00 | 0.56 ± 0.00 | 0 |
| GP article (21) | 100 | 0.0775 ± 0.0000 | 1.50 ± 0.00 | 22.34 ± 0.00 | 0.61 ± 0.00 | 0 |
| GP article (21) | 200 | 0.0895 ± 0.0000 | 1.72 ± 0.00 | 36.56 ± 0.00 | 0.79 ± 0.00 | 0 |
| GP article (21) | 400 | 1.4482 ± 0.0000 | 15.44 ± 0.00 | 181.42 ± 0.00 | 5.55 ± 0.00 | 0 |

## Graphiques

![indicateurs.png](indicateurs.png)
