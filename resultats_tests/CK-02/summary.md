# CK-02 — Configuration de référence et intervalle optimal

- **Domaine / cas** : Article — checkpointing (tâche générique) / pannes
- **But** : Établir le gain du checkpoint dans la configuration de l'article (Young, φ/K*, sans checkpoint) et vérifier que l'intervalle de Young est proche de l'optimum simulé.
- **Mesures** : temps moyen ± IC95, gain apparié, travail perdu, sauvegardes, reprises ; balayage de l'intervalle
- **Origine** : article (Table 7, Fig. 14)
- **Profil** : complet · durée 7.6 s · 2026-12-12T07:29:48
- **Verdict** : OK

**Résultat clé** : gain Young 44.5 ± 3.0 % ; meilleur intervalle simulé ≈ 5.0 s (Young 4.472 s)

| Stratégie | I (s) | Temps ± IC95 (s) | Gain (%) | Perdu (s) | Sauvegardes (s) | Reprises (s) | Pannes | Redémarrages |
|---|---|---|---|---|---|---|---|---|
| aucun | — | 76.31 ± 2.28 | — | 39.3 | 0 | 6.99 | 3.5 | 3.5 |
| young | 4.47 | 42.35 ± 0.54 | 44.5 ± 3.0 | 7.26 | 3.26 | 1.83 | 2.09 | 0.521 |
| K* | 4.29 | 42.35 ± 0.54 | 44.5 ± 3.0 | 7.26 | 3.26 | 1.83 | 2.09 | 0.521 |

Modèle : K* = 7, H(K*) = 39.08 s, H sans checkpoint = 76.60 s.

## Graphiques

![temps_selon_intervalle.png](temps_selon_intervalle.png)
![decomposition.png](decomposition.png)
