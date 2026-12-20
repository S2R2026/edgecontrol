# AR-06 — Taux de panne (Table 8, Fig. 15)

- **Domaine / cas** : Article — reproduction des tables de l'article / réplication
- **But** : Vérifier que le simulateur reproduit la Table 8 (η ∈ {0 ; 0,01 ; 0,05}).
- **Mesures** : K*, Iopt, H(K*), MC avec et sans checkpoint
- **Origine** : article (Table 8, Fig. 15)
- **Profil** : complet · durée 2.5 s · 2026-12-12T12:40:08
- **Verdict** : REPRODUIT

**Résultat clé** : 15/15 valeurs de l'article reproduites à la précision publiée, 0 à moins de 1 %, 0 en écart

| Élément | Grandeur | Article | Campagne | Écart | Écart (%) | Statut |
|---|---|---|---|---|---|---|
| η = 0.0 | K* | 1 | 1 | 0 | 0 | REPRODUIT |
| η = 0.0 | Iopt (s) | 30 | 30 | 0 | 0 | REPRODUIT |
| η = 0.0 | H(K*) (s) | 30.5 | 30.5 | 0 | 0 | REPRODUIT |
| η = 0.0 | MC avec (s) | 30 | 30 | 0 | 0 | REPRODUIT |
| η = 0.0 | MC sans (s) | 30 | 30 | 0 | 0 | REPRODUIT |
| η = 0.01 | K* | 3 | 3 | 0 | 0 | REPRODUIT |
| η = 0.01 | Iopt (s) | 10 | 10 | 0 | 0 | REPRODUIT |
| η = 0.01 | H(K*) (s) | 33.43 | 33.4291 | -0.0009 | -0 | REPRODUIT |
| η = 0.01 | MC avec (s) | 33.77 | 33.773 | 0.003 | 0.01 | REPRODUIT |
| η = 0.01 | MC sans (s) | 35.7 | 35.6977 | -0.0023 | -0.01 | REPRODUIT |
| η = 0.05 | K* | 7 | 7 | 0 | 0 | REPRODUIT |
| η = 0.05 | Iopt (s) | 4.29 | 4.2857 | -0.0043 | -0.1 | REPRODUIT |
| η = 0.05 | H(K*) (s) | 39.08 | 39.0779 | -0.0021 | -0.01 | REPRODUIT |
| η = 0.05 | MC avec (s) | 42.63 | 42.6331 | 0.0031 | 0.01 | REPRODUIT |
| η = 0.05 | MC sans (s) | 77.08 | 77.0751 | -0.0049 | -0.01 | REPRODUIT |

## Graphiques

![taux_de_panne.png](taux_de_panne.png)
