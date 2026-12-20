# AR-02 — Performance nominale (Table 4, Fig. 11)

- **Domaine / cas** : Article — reproduction des tables de l'article / réplication
- **But** : Vérifier que le simulateur reproduit la Table 4 (PID, PID-DE, loi GP (21) sur 10 s).
- **Mesures** : IAE, ISE, dépassement, montée, réponse, erreur finale, Eσ ; courbes σ(t)
- **Origine** : article (Table 4, Fig. 11)
- **Profil** : complet · durée 0.0 s · 2026-12-12T12:40:02
- **Verdict** : REPRODUIT (≤ 1 %)

**Résultat clé** : 16/21 valeurs de l'article reproduites à la précision publiée, 5 à moins de 1 %, 0 en écart

| Élément | Grandeur | Article | Campagne | Écart | Écart (%) | Statut |
|---|---|---|---|---|---|---|
| Baseline PID | IAE | 0.77867 | 0.77934 | 0.00067 | 0.09 | PROCHE (< 1 %) |
| Baseline PID | ISE | 0.36127 | 0.36131 | 4e-05 | 0.01 | PROCHE (< 1 %) |
| Baseline PID | Dépassement (%) | 9.431 | 9.38894 | -0.04206 | -0.45 | PROCHE (< 1 %) |
| Baseline PID | Montée (s) | 0.55 | 0.55 | 0 | 0 | REPRODUIT |
| Baseline PID | Réponse (s) | 6 | 6.05 | 0.05 | 0.83 | REPRODUIT |
| Baseline PID | Erreur finale | 0.00608 | 0.00612 | 4e-05 | 0.66 | PROCHE (< 1 %) |
| Baseline PID | Eσ | 43.09 | 43.0791 | -0.0109 | -0.03 | PROCHE (< 1 %) |
| PID-DE | IAE | 0.66829 | 0.66829 | 0 | 0 | REPRODUIT |
| PID-DE | ISE | 0.34139 | 0.34139 | 0 | 0 | REPRODUIT |
| PID-DE | Dépassement (%) | 0.355 | 0.35504 | 4e-05 | 0.01 | REPRODUIT |
| PID-DE | Montée (s) | 0.65 | 0.65 | 0 | 0 | REPRODUIT |
| PID-DE | Réponse (s) | 5.3 | 5.3 | 0 | 0 | REPRODUIT |
| PID-DE | Erreur finale | 0.00488 | 0.00488 | 0 | 0 | REPRODUIT |
| PID-DE | Eσ | 43.75 | 43.7502 | 0.0002 | 0 | REPRODUIT |
| GP (21) | IAE | 1.17379 | 1.17379 | 0 | 0 | REPRODUIT |
| GP (21) | ISE | 0.51958 | 0.51958 | 0 | 0 | REPRODUIT |
| GP (21) | Dépassement (%) | 16.296 | 16.2964 | 0.00038 | 0 | REPRODUIT |
| GP (21) | Montée (s) | 0.9 | 0.9 | 0 | 0 | REPRODUIT |
| GP (21) | Réponse (s) | — | — | — | — | REPRODUIT |
| GP (21) | Erreur finale | 0.04689 | 0.04689 | 0 | 0 | REPRODUIT |
| GP (21) | Eσ | 35.67 | 35.6677 | -0.0023 | -0.01 | REPRODUIT |

## Graphiques

![effort_nominal.png](effort_nominal.png)
