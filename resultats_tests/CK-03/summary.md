# CK-03 — Sensibilité au taux de panne η

- **Domaine / cas** : Article — checkpointing (tâche générique) / pannes
- **But** : Situer à partir de quelle fréquence de pannes le checkpoint devient utile (η de 0 à 0,2 s⁻¹).
- **Mesures** : temps moyen, gain, H(K*)
- **Origine** : article (Table 8), étendu
- **Profil** : complet · durée 13.6 s · 2026-12-12T07:30:03
- **Verdict** : OK

**Résultat clé** : gain Young : 6.3 % à η = 0,01 ; 44.1 % à 0,05 ; 96.8 % à 0,2

| η (s⁻¹) | Stratégie | Temps ± IC95 (s) | Gain (%) | H(K*) (s) | Choix du modèle | Restaurations échouées | Sauvegardes interrompues |
|---|---|---|---|---|---|---|---|
| 0 | aucun | 30.00 ± 0.00 | — | 30.5 | sans checkpoint | 0 | 0 |
| 0 | young | 30.00 ± 0.00 | 0.0 ± 0.0 | 30.5 | sans checkpoint | 0 | 0 |
| 0 | K* | 30.00 ± 0.00 | 0.0 ± 0.0 | 30.5 | sans checkpoint | 0 | 0 |
| 0.005 | aucun | 32.80 ± 0.49 | — | 32.3 | K=2 | 0 | 0 |
| 0.005 | young | 32.65 ± 0.29 | 0.4 ± 0.9 | 32.3 | K=2 | 0.009 | 0.007 |
| 0.005 | K* | 32.20 ± 0.30 | 1.8 ± 0.9 | 32.3 | K=2 | 0.007 | 0.004 |
| 0.01 | aucun | 35.63 ± 0.70 | — | 33.4 | K=3 | 0 | 0 |
| 0.01 | young | 33.40 ± 0.34 | 6.3 ± 1.6 | 33.4 | K=3 | 0.024 | 0.007 |
| 0.01 | K* | 33.40 ± 0.34 | 6.3 ± 1.6 | 33.4 | K=3 | 0.024 | 0.007 |
| 0.02 | aucun | 42.09 ± 1.18 | — | 35.2 | K=4 | 0 | 0 |
| 0.02 | young | 35.69 ± 0.43 | 15.2 ± 2.5 | 35.2 | K=4 | 0.054 | 0.037 |
| 0.02 | K* | 35.69 ± 0.43 | 15.2 ± 2.5 | 35.2 | K=4 | 0.054 | 0.037 |
| 0.05 | aucun | 75.82 ± 3.23 | — | 39.1 | K=7 | 0 | 0 |
| 0.05 | young | 42.37 ± 0.78 | 44.1 ± 4.3 | 39.1 | K=7 | 0.165 | 0.159 |
| 0.05 | K* | 42.37 ± 0.78 | 44.1 ± 4.3 | 39.1 | K=7 | 0.165 | 0.159 |
| 0.1 | aucun | 222.40 ± 12.34 | — | 44.6 | K=11 | 0 | 0 |
| 0.1 | young | 54.45 ± 1.41 | 75.5 ± 5.6 | 44.6 | K=11 | 0.424 | 0.514 |
| 0.1 | K* | 53.53 ± 1.34 | 75.9 ± 5.6 | 44.6 | K=11 | 0.418 | 0.57 |
| 0.2 | aucun | 2820.46 ± 174.12 | — | 55 | K=16 | 0 | 0 |
| 0.2 | young | 89.82 ± 3.31 | 96.8 ± 6.2 | 55 | K=16 | 1.35 | 1.94 |
| 0.2 | K* | 87.47 ± 3.24 | 96.9 ± 6.2 | 55 | K=16 | 1.34 | 2.31 |

## Graphiques

![balayage.png](balayage.png)
