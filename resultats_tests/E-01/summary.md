# E-01 — Exactitude de la reprise par variante

- **Domaine / cas** : Compatibilité avec le checkpointing / validation
- **But** : Prouver qu'après rollbacks et redémarrages, sous pannes fréquentes (η = 0,2 s⁻¹), chaque variante retrouve exactement la loi et le θ de l'exécution sans panne (état du bandit RL et de la DE compris), avec des restaurations fiables (p = 1) puis non fiables (p = 0,5).
- **Mesures** : loi et θ identiques, évaluations utiles identiques
- **Origine** : 8 configurations × 10 graines × p ∈ {1 ; 0,5}
- **Profil** : complet · durée 2941.3 s · 2026-12-19T14:11:02
- **Verdict** : OK

**Résultat clé** : reprise exacte : 160/160 runs (loi, θ et évaluations identiques)

Pannes fréquentes (η = 0,2 s⁻¹), intervalle de Young, restaurations fiables (p = 1) puis non fiables (p = 0,5). Référence : même graine sans panne. L'état sauvegardé contient la population, les coûts, le générateur aléatoire et, pour les variantes, la table Q et le journal du bandit (R) et les compteurs de la DE (M).

| Configuration | Runs identiques | Pannes / run | Rollbacks / run | Redémarrages / run |
|---|---|---|---|---|
| GP | 20/20 | 14.2 | 6.2 | 8.1 |
| GP-M | 20/20 | 141.6 | 54.2 | 87.3 |
| GP-R | 20/20 | 3.6 | 1.9 | 1.8 |
| GP-C | 20/20 | 4.2 | 2.4 | 1.8 |
| GP-MR | 20/20 | 22.4 | 9.8 | 12.7 |
| GP-MC | 20/20 | 11.8 | 6.0 | 5.8 |
| GP-CR | 20/20 | 9.7 | 5.0 | 4.8 |
| GP-MCR | 20/20 | 55.8 | 23.9 | 31.9 |

