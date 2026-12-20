# C-01 — Robustesse au bruit de mesure

- **Domaine / cas** : Robustesse des lois produites / robustesse
- **But** : Vérifier que les lois des variantes ne gagnent pas en θ au prix d'une commande plus agitée sous bruit.
- **Mesures** : IAE, énergie, chatter, erreur finale pour un bruit de 0 à 0,1
- **Origine** : lois de B-01 ; bruit {0 ; 0,02 ; 0,05 ; 0,1}
- **Profil** : complet · durée 12.6 s · 2026-12-19T13:09:35
- **Verdict** : À DISCUTER

**Résultat clé** : IAE sous bruit 0,1 / IAE sans bruit : GP 1.05 ; dégradation > GP +10 % : GP-MR

Lois de B-01 ; bruit de mesure gaussien d'écart-type 0 à 0.1 ; 10 tirages par loi et niveau ; médianes par configuration.

| Configuration | IAE sans bruit | IAE bruit 0.1 | Rapport | Chatter bruit 0.1 | Énergie bruit 0.1 |
|---|---|---|---|---|---|
| GP | 1.881 | 1.966 | 1.05 | 4.77 | 33.09 |
| GP-M | 1.397 | 1.538 | 1.10 | 4.55 | 33.83 |
| GP-R | 1.652 | 1.816 | 1.10 | 3.82 | 34.18 |
| GP-C | 1.343 | 1.385 | 1.03 | 6.25 | 33.91 |
| GP-MR | 1.995 | 2.816 | 1.41 | 3.25 | 32.09 |
| GP-MC | 1.083 | 1.180 | 1.09 | 8.96 | 35.70 |
| GP-CR | 1.343 | 1.427 | 1.06 | 8.38 | 35.77 |
| GP-MCR | 1.098 | 1.256 | 1.14 | 8.77 | 36.43 |

## Graphiques

![graphique.png](graphique.png)
