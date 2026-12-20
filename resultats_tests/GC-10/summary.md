# GC-10 — Effet du checkpoint sur la commande en boucle fermée

- **Domaine / cas** : Article — GP + checkpointing / pannes
- **But** : Traduire le gain de calcul en qualité de commande : erreur de suivi supplémentaire due au délai de déploiement de la loi GP (loi de repli jusqu'au déploiement), avec et sans checkpoint.
- **Mesures** : erreur de suivi supplémentaire (IAE), gain apparié, 99ᵉ centile, selon η
- **Origine** : nouveau (section 5.5)
- **Profil** : complet · durée 37.7 s · 2026-12-19T12:51:05
- **Verdict** : OK

**Résultat clé** : η = 0.05 : erreur de suivi supplémentaire due au délai de déploiement 9.85 ± 3.84 sans checkpoint, 7.44 ± 3.13 avec (gain 24.4 ± 12.7 %)

Loi de repli `σ = 2*e` jusqu'au déploiement de la loi GP, puis loi GP. Pour chaque paire de runs, les trois simulations (déploiement immédiat, sans checkpoint, avec checkpoint) couvrent le même horizon max(T) + 20 s ; erreur supplémentaire = IAE avec délai − IAE avec déploiement immédiat. Temps de déploiement = temps CVM mesuré par GC-05 (mêmes runs appariés).

| η (s⁻¹) | Erreur supplémentaire sans checkpoint | Avec checkpoint (Young) | Gain apparié | 99ᵉ centile sans | 99ᵉ centile avec |
|---|---|---|---|---|---|
| 0.01 | 6.55 ± 3.53 | 6.51 ± 3.54 | 0.6 ± 2.3 % | 25.5 | 26.1 |
| 0.02 | 7.21 ± 3.63 | 6.80 ± 3.13 | 5.7 ± 8.0 % | 38.5 | 29.1 |
| 0.05 | 9.85 ± 3.84 | 7.44 ± 3.13 | 24.4 ± 12.7 % | 101.7 | 29.1 |
| 0.1 | 16.06 ± 4.72 | 7.95 ± 1.42 | 50.5 ± 22.9 % | 191.2 | 45.4 |
| 0.2 | 102.49 ± 44.38 | 9.63 ± 1.85 | 90.6 ± 42.8 % | 2269.4 | 60.4 |

## Graphiques

![erreur_suivi_delai.png](erreur_suivi_delai.png)
