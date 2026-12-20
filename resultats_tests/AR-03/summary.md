# AR-03 — Perturbation à 6 s (Table 5, Fig. 12)

- **Domaine / cas** : Article — reproduction des tables de l'article / réplication
- **But** : Vérifier que le simulateur reproduit la Table 5 (choc de −0,5 à 6 s, simulation de 12 s).
- **Mesures** : temps de récupération, écart maximal, IAE après
- **Origine** : article (Table 5, Fig. 12)
- **Profil** : complet · durée 0.0 s · 2026-12-12T12:40:02
- **Verdict** : REPRODUIT

**Résultat clé** : 9/9 valeurs de l'article reproduites à la précision publiée, 0 à moins de 1 %, 0 en écart

| Élément | Grandeur | Article | Campagne | Écart | Écart (%) | Statut |
|---|---|---|---|---|---|---|
| Baseline PID | Récupération (s) | 2.15 | 2.15 | 0 | 0 | REPRODUIT |
| Baseline PID | Écart maximal | 0.52 | 0.52 | 0 | 0.01 | REPRODUIT |
| Baseline PID | IAE après | 0.301 | 0.30084 | -0.00016 | -0.05 | REPRODUIT |
| PID-DE | Récupération (s) | 1.15 | 1.15 | 0 | 0 | REPRODUIT |
| PID-DE | Écart maximal | 0.516 | 0.51561 | -0.00039 | -0.08 | REPRODUIT |
| PID-DE | IAE après | 0.215 | 0.21542 | 0.00042 | 0.2 | REPRODUIT |
| GP (21) | Récupération (s) | 4.15 | 4.15 | 0 | 0 | REPRODUIT |
| GP (21) | Écart maximal | 0.548 | 0.54772 | -0.00028 | -0.05 | REPRODUIT |
| GP (21) | IAE après | 0.63 | 0.6298 | -0.0002 | -0.04 | REPRODUIT |

## Graphiques

![perturbation.png](perturbation.png)
