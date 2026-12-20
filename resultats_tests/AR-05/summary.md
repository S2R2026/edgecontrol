# AR-05 — Avec et sans checkpoint (Table 7, Fig. 14)

- **Domaine / cas** : Article — reproduction des tables de l'article / réplication
- **But** : Vérifier que le simulateur reproduit la Table 7 (200 runs Monte-Carlo, graine 7).
- **Mesures** : temps moyen, gain
- **Origine** : article (Table 7, Fig. 14)
- **Profil** : complet · durée 2.4 s · 2026-12-12T12:40:05
- **Verdict** : REPRODUIT

**Résultat clé** : 5/5 valeurs de l'article reproduites à la précision publiée, 0 à moins de 1 %, 0 en écart

| Élément | Grandeur | Article | Campagne | Écart | Écart (%) | Statut |
|---|---|---|---|---|---|---|
| Sans checkpoint | Temps moyen (s) | 77.08 | 77.0751 | -0.0049 | -0.01 | REPRODUIT |
| Young | Temps moyen (s) | 42.63 | 42.6331 | 0.0031 | 0.01 | REPRODUIT |
| Intervalle du modèle | Temps moyen (s) | 42.63 | 42.6331 | 0.0031 | 0.01 | REPRODUIT |
| Young | Gain (%) | 44.69 | 44.6938 | 0.0038 | 0.01 | REPRODUIT |
| Intervalle du modèle | Gain (%) | 44.69 | 44.6938 | 0.0038 | 0.01 | REPRODUIT |

## Graphiques

![avec_sans_checkpoint.png](avec_sans_checkpoint.png)
