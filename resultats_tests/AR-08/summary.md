# AR-08 — Fiabilité de la restauration (Table 10, Fig. 17)

- **Domaine / cas** : Article — reproduction des tables de l'article / réplication
- **But** : Vérifier que le simulateur reproduit la Table 10 (p de 0 à 1).
- **Mesures** : H(K*), MC avec et sans, travail perdu, gain
- **Origine** : article (Table 10, Fig. 17)
- **Profil** : complet · durée 3.2 s · 2026-12-12T12:40:17
- **Verdict** : REPRODUIT

**Résultat clé** : 20/20 valeurs de l'article reproduites à la précision publiée, 0 à moins de 1 %, 0 en écart

| Élément | Grandeur | Article | Campagne | Écart | Écart (%) | Statut |
|---|---|---|---|---|---|---|
| p = 0.0 | H(K*) (s) | 41.63 | 41.6326 | 0.0026 | 0.01 | REPRODUIT |
| p = 0.0 | MC avec (s) | 93.03 | 93.0281 | -0.0019 | -0 | REPRODUIT |
| p = 0.0 | MC sans (s) | 77.08 | 77.0751 | -0.0049 | -0.01 | REPRODUIT |
| p = 0.0 | Travail perdu (s) | 47.47 | 47.4656 | -0.0044 | -0.01 | REPRODUIT |
| p = 0.0 | Gain (%) | -20.69 | -20.6928 | -0.0028 | 0.01 | REPRODUIT |
| p = 0.5 | H(K*) (s) | 40.21 | 40.2133 | 0.0033 | 0.01 | REPRODUIT |
| p = 0.5 | MC avec (s) | 61.77 | 61.7715 | 0.0015 | 0 | REPRODUIT |
| p = 0.5 | MC sans (s) | 77.08 | 77.0751 | -0.0049 | -0.01 | REPRODUIT |
| p = 0.5 | Travail perdu (s) | 22.74 | 22.739 | -0.001 | -0 | REPRODUIT |
| p = 0.5 | Gain (%) | 19.86 | 19.8625 | 0.0025 | 0.01 | REPRODUIT |
| p = 0.9 | H(K*) (s) | 39.08 | 39.0779 | -0.0021 | -0.01 | REPRODUIT |
| p = 0.9 | MC avec (s) | 42.63 | 42.6331 | 0.0031 | 0.01 | REPRODUIT |
| p = 0.9 | MC sans (s) | 77.08 | 77.0751 | -0.0049 | -0.01 | REPRODUIT |
| p = 0.9 | Travail perdu (s) | 7.5 | 7.5006 | 0.0006 | 0.01 | REPRODUIT |
| p = 0.9 | Gain (%) | 44.69 | 44.6938 | 0.0038 | 0.01 | REPRODUIT |
| p = 1.0 | H(K*) (s) | 38.79 | 38.794 | 0.004 | 0.01 | REPRODUIT |
| p = 1.0 | MC avec (s) | 38.84 | 38.838 | -0.002 | -0.01 | REPRODUIT |
| p = 1.0 | MC sans (s) | 77.08 | 77.0751 | -0.0049 | -0.01 | REPRODUIT |
| p = 1.0 | Travail perdu (s) | 4.44 | 4.4405 | 0.0005 | 0.01 | REPRODUIT |
| p = 1.0 | Gain (%) | 49.61 | 49.6108 | 0.0008 | 0 | REPRODUIT |

## Graphiques

![fiabilite_restauration.png](fiabilite_restauration.png)
