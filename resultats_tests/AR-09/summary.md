# AR-09 — Modèle contre Monte-Carlo (Table 11, Fig. 18)

- **Domaine / cas** : Article — reproduction des tables de l'article / réplication
- **But** : Vérifier que le simulateur reproduit la Table 11 (quatre configurations).
- **Mesures** : H(K*), MC, ΔH
- **Origine** : article (Table 11, Fig. 18)
- **Profil** : complet · durée 2.1 s · 2026-12-12T12:40:20
- **Verdict** : REPRODUIT

**Résultat clé** : 12/12 valeurs de l'article reproduites à la précision publiée, 0 à moins de 1 %, 0 en écart

| Élément | Grandeur | Article | Campagne | Écart | Écart (%) | Statut |
|---|---|---|---|---|---|---|
| η = 0, φc = 10 | H(K*) (s) | 40 | 40 | 0 | 0 | REPRODUIT |
| η = 0, φc = 10 | MC (s) | 30 | 30 | 0 | 0 | REPRODUIT |
| η = 0, φc = 10 | ΔH (s) | -10 | -10 | 0 | -0 | REPRODUIT |
| η = 0,01, φc = 10 | H(K*) (s) | 49.5 | 49.5022 | 0.0022 | 0 | REPRODUIT |
| η = 0,01, φc = 10 | MC (s) | 35.7 | 35.6977 | -0.0023 | -0.01 | REPRODUIT |
| η = 0,01, φc = 10 | ΔH (s) | -13.8 | -13.8 | 0 | -0 | REPRODUIT |
| η = 0,05, p = 0,9 | H(K*) (s) | 39.08 | 39.0779 | -0.0021 | -0.01 | REPRODUIT |
| η = 0,05, p = 0,9 | MC (s) | 42.63 | 42.6331 | 0.0031 | 0.01 | REPRODUIT |
| η = 0,05, p = 0,9 | ΔH (s) | 3.55 | 3.55 | 0 | 0 | REPRODUIT |
| η = 0,05, p = 0 | H(K*) (s) | 41.63 | 41.6326 | 0.0026 | 0.01 | REPRODUIT |
| η = 0,05, p = 0 | MC (s) | 93.03 | 93.0281 | -0.0019 | -0 | REPRODUIT |
| η = 0,05, p = 0 | ΔH (s) | 51.4 | 51.4 | 0 | 0 | REPRODUIT |

## Graphiques

![modele_contre_mc.png](modele_contre_mc.png)
