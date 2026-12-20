# AR-04 — Bruit de mesure 10 % (Table 6, Fig. 13)

- **Domaine / cas** : Article — reproduction des tables de l'article / réplication
- **But** : Vérifier que le simulateur reproduit la Table 6 (bruit 0,1, 5 tirages, moyenne ± écart-type).
- **Mesures** : ISE, chatter, Eσ
- **Origine** : article (Table 6, Fig. 13)
- **Profil** : complet · durée 0.1 s · 2026-12-12T12:40:03
- **Verdict** : REPRODUIT

**Résultat clé** : 18/18 valeurs de l'article reproduites à la précision publiée, 0 à moins de 1 %, 0 en écart

| Élément | Grandeur | Article | Campagne | Écart | Écart (%) | Statut |
|---|---|---|---|---|---|---|
| Baseline PID | ISE moyenne | 0.359 | 0.35887 | -0.00013 | -0.04 | REPRODUIT |
| Baseline PID | ISE écart-type | 0.0261 | 0.026073 | -2.7e-05 | -0.1 | REPRODUIT |
| Baseline PID | Chatter moyenne | 193 | 192.938 | -0.0617 | -0.03 | REPRODUIT |
| Baseline PID | Chatter écart-type | 9.37 | 9.3727 | 0.0027 | 0.03 | REPRODUIT |
| Baseline PID | Eσ moyenne | 579 | 579.355 | 0.3545 | 0.06 | REPRODUIT |
| Baseline PID | Eσ écart-type | 48 | 47.9969 | -0.0031 | -0.01 | REPRODUIT |
| PID-DE | ISE moyenne | 0.335 | 0.33451 | -0.00049 | -0.15 | REPRODUIT |
| PID-DE | ISE écart-type | 0.0295 | 0.029544 | 4.4e-05 | 0.15 | REPRODUIT |
| PID-DE | Chatter moyenne | 262 | 262.016 | 0.0159 | 0.01 | REPRODUIT |
| PID-DE | Chatter écart-type | 12.8 | 12.8303 | 0.0303 | 0.24 | REPRODUIT |
| PID-DE | Eσ moyenne | 1050 | 1053.47 | 3.4657 | 0.33 | REPRODUIT |
| PID-DE | Eσ écart-type | 89.2 | 89.2266 | 0.0266 | 0.03 | REPRODUIT |
| GP (21) | ISE moyenne | 0.526 | 0.52595 | -5e-05 | -0.01 | REPRODUIT |
| GP (21) | ISE écart-type | 0.00856 | 0.0085592 | -8e-07 | -0.01 | REPRODUIT |
| GP (21) | Chatter moyenne | 7.88 | 7.8844 | 0.0044 | 0.06 | REPRODUIT |
| GP (21) | Chatter écart-type | 0.431 | 0.43083 | -0.00017 | -0.04 | REPRODUIT |
| GP (21) | Eσ moyenne | 37.1 | 37.0711 | -0.0289 | -0.08 | REPRODUIT |
| GP (21) | Eσ écart-type | 0.649 | 0.64897 | -3e-05 | -0.01 | REPRODUIT |

