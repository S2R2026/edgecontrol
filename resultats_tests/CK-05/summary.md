# CK-05 — Restaurations échouées (p)

- **Domaine / cas** : Article — checkpointing (tâche générique) / pannes
- **But** : Mesurer l'effet d'un checkpoint corrompu ou d'une SVM indisponible : à partir de quelle fiabilité de restauration le checkpoint est rentable.
- **Mesures** : temps moyen, restaurations échouées, redémarrages, écart au modèle
- **Origine** : article (Table 10), étendu
- **Profil** : complet · durée 5.3 s · 2026-12-12T07:30:17
- **Verdict** : OK

**Résultat clé** : gain φ/K* : -19.1 % à p = 0 ; 20.6 % à p = 0,5 ; 48.8 % à p = 1 ; écart modèle à p = 0 : -48.7 s

| p (restauration réussie) | Stratégie | Temps ± IC95 (s) | Gain (%) | H(K*) (s) | Choix du modèle | Restaurations échouées | Sauvegardes interrompues |
|---|---|---|---|---|---|---|---|
| 0 | aucun | 75.82 ± 3.23 | — | 41.6 | K=7 | 0 | 0 |
| 0 | young | 90.30 ± 4.18 | -19.1 ± 4.9 | 41.6 | K=7 | 2.93 | 0.351 |
| 0 | K* | 90.30 ± 4.18 | -19.1 ± 4.9 | 41.6 | K=7 | 2.93 | 0.351 |
| 0.25 | aucun | 75.82 ± 3.23 | — | 40.9 | K=7 | 0 | 0 |
| 0.25 | young | 73.70 ± 2.99 | 2.8 ± 4.4 | 40.9 | K=7 | 1.91 | 0.274 |
| 0.25 | K* | 73.70 ± 2.99 | 2.8 ± 4.4 | 40.9 | K=7 | 1.91 | 0.274 |
| 0.5 | aucun | 75.82 ± 3.23 | — | 40.2 | K=7 | 0 | 0 |
| 0.5 | young | 60.21 ± 2.18 | 20.6 ± 4.3 | 40.2 | K=7 | 1.12 | 0.24 |
| 0.5 | K* | 60.21 ± 2.18 | 20.6 ± 4.3 | 40.2 | K=7 | 1.12 | 0.24 |
| 0.75 | aucun | 75.82 ± 3.23 | — | 39.5 | K=7 | 0 | 0 |
| 0.75 | young | 48.08 ± 1.24 | 36.6 ± 4.5 | 39.5 | K=7 | 0.468 | 0.188 |
| 0.75 | K* | 48.08 ± 1.24 | 36.6 ± 4.5 | 39.5 | K=7 | 0.468 | 0.188 |
| 0.9 | aucun | 75.82 ± 3.23 | — | 39.1 | K=7 | 0 | 0 |
| 0.9 | young | 42.37 ± 0.78 | 44.1 ± 4.3 | 39.1 | K=7 | 0.165 | 0.159 |
| 0.9 | K* | 42.37 ± 0.78 | 44.1 ± 4.3 | 39.1 | K=7 | 0.165 | 0.159 |
| 1 | aucun | 75.82 ± 3.23 | — | 38.8 | K=7 | 0 | 0 |
| 1 | young | 38.79 ± 0.32 | 48.8 ± 4.1 | 38.8 | K=7 | 0 | 0.144 |
| 1 | K* | 38.79 ± 0.32 | 48.8 ± 4.1 | 38.8 | K=7 | 0 | 0.144 |

## Graphiques

![balayage.png](balayage.png)
