# D-05 — Sensibilité du déclencheur de la ré-optimisation

- **Domaine / cas** : Ré-optimisation en ligne / ré-optimisation
- **But** : Régler le déclencheur de l'article (éq. trigger) : pour une fenêtre W et un seuil θ_th = (1 + τ) × coût au déploiement, mesurer le délai de détection d'un changement du procédé et les fausses alertes sans changement, sans puis avec bruit de mesure.
- **Mesures** : taux et délai de détection, taux de fausses alertes, sans et avec bruit de mesure 0,1
- **Origine** : k : 2 → 4 ; W ∈ {100 ; 200 ; 400} pas, τ ∈ {0,1 ; 0,2 ; 0,5} ; loi GP standard, 30 runs
- **Profil** : complet · durée 23.6 s · 2026-12-19T13:21:59
- **Verdict** : À DISCUTER

**Résultat clé** : réglage de D-04 (W = 200 pas, τ = 0.2) : détection 30/30 en 10.0 s (médiane), fausses alertes sous bruit 30/30 ; réglages sans fausse alerte et à détection complète sous bruit : 0/9

Loi en place : GP standard appris sur le procédé nominal (graine 43 + r). Exploitation continue (consigne alternant 1 / 0 toutes les 10 s, comme D-04). Détection : procédé modifié (k : 2 → 4) sur 60 s ; fausses alertes : procédé nominal inchangé sur 120 s. Seuil θ_th = (1 + τ) × coût moyen des W premiers pas sur le procédé nominal, mesuré dans les mêmes conditions (sans ou avec bruit de mesure 0.1). Une fausse alerte est un dépassement du seuil sans changement du procédé.

| W (pas) | τ | Détection | Délai médian (s) | Détection sous bruit | Délai médian sous bruit (s) | Fausses alertes | Fausses alertes sous bruit |
|---|---|---|---|---|---|---|---|
| 100 (5 s) | 0.1 | 30/30 | 5.0 | 30/30 | 5.0 | 29/30 | 29/30 |
| 100 (5 s) | 0.2 | 30/30 | 5.0 | 30/30 | 5.0 | 28/30 | 29/30 |
| 100 (5 s) | 0.5 | 30/30 | 5.0 | 30/30 | 5.0 | 27/30 | 28/30 |
| 200 (10 s) | 0.1 | 30/30 | 10.0 | 30/30 | 10.0 | 30/30 | 30/30 |
| 200 (10 s) | 0.2 | 30/30 | 10.0 | 30/30 | 10.0 | 29/30 | 30/30 |
| 200 (10 s) | 0.5 | 30/30 | 10.0 | 30/30 | 10.0 | 28/30 | 28/30 |
| 400 (20 s) | 0.1 | 4/30 | 20.0 | 4/30 | 20.0 | 2/30 | 1/30 |
| 400 (20 s) | 0.2 | 4/30 | 20.0 | 4/30 | 20.0 | 2/30 | 1/30 |
| 400 (20 s) | 0.5 | 1/30 | 21.9 | 1/30 | 29.6 | 1/30 | 1/30 |

Réglages sans fausse alerte et à détection complète sous bruit : aucun.

## Graphiques

![graphique.png](graphique.png)
