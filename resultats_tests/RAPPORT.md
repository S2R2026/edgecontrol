# Rapport des tests de performance EdgeControl

Profil : complet · généré le 2026-12-19T14:24:27

| Test | Cas | Titre | État | Verdict | Résultat clé |
|---|---|---|---|---|---|
| GP-01 | normal | Génération et performance nominale des lois | terminé | OK | θ GP 0.1191 ± 0.0131 contre PID-DE 0.0779 ± 0.0000 (30 graines) |
| GP-02 | normal | Convergence et budget de recherche | terminé | OK | arrêt après 19.5 ± 4.0 générations sur 50 prévues ; stagnation : 30 |
| GP-03 | normal | Variantes de GP | terminé | OK | meilleure variante : tournoi + ∫e, de/dt (θ 0.1001 ± 0.0071, erreur finale 0.0809 ± 0.0315) |
| GP-04 | normal | Robustesse au bruit de mesure | terminé | OK | chatter à bruit 0,1 : GP 7.4 ± 0.8, PID-DE 268.4 ± 1.5 |
| GP-05 | normal | Rejet de perturbation | terminé | OK | choc 0,5 à t = 10 s : récupération GP 12.51 ± 1.64 s, PID-DE 1.20 ± 0.01 s |
| GP-06 | normal | Comparaison équitable GP / PID | terminé | OK | θ : GP initialisé avec PID-DE 0.0779 ± 0.0000 (≤ PID-DE pour 30/30 graines) ; chatter sous bruit : PID-DE 267 → 40 (saturé + filtré), GP 7 |
| GP-07 | normal | Sensibilité aux variations du procédé | terminé | OK | raideur doublée (k × 2) : θ dégradé de 177.7 ± 14.6 % pour GP, 124.2 ± 0.2 % pour PID-DE |
| GP-08 | normal | Effet du retard réseau de l'edge | terminé | OK | retard 200 ms : IAE GP 3.86 ± 2.04, PID-DE 9.95 ± 1.37 ; instables à 400 ms : GP 4/30, PID-DE 30/30 |
| GP-09 | normal | Généralité sur d'autres procédés | terminé | OK | Moteur à courant continu : θ GP 0.027 ± 0.001 / PID-DE 0.017 ± 0.001 ; Procédé instable (a = 0,8) : θ GP 0.009 ± 0.001 / PID-DE 0.009 ± 0.000 ; Réservoir (non linéaire) : θ GP 0.018 ± 0.002 / PID-DE 0.011 ± 0.000 |
| GP-10 | pannes | Panne de CVM pendant l'exploitation de la loi | terminé | OK | panne de 5 s en régime établi (maintien) : dérive GP 0.178 ± 0.061, PID-DE 0.005 ± 0.001 |
| CK-01 | normal | Coût du checkpointing sans panne | terminé | OK | sans panne, φc = 0,5 et I = 5 s coûtent 8.3 % ; pire cas 400 % (φc = 5.0, I = 1.0 s) |
| CK-02 | pannes | Configuration de référence et intervalle optimal | terminé | OK | gain Young 44.5 ± 3.0 % ; meilleur intervalle simulé ≈ 5.0 s (Young 4.472 s) |
| CK-03 | pannes | Sensibilité au taux de panne η | terminé | OK | gain Young : 6.3 % à η = 0,01 ; 44.1 % à 0,05 ; 96.8 % à 0,2 |
| CK-04 | pannes | Sensibilité au coût de sauvegarde φc | terminé | OK | le modèle avec option K = 0 conseille « sans checkpoint » pour 4 configurations ; K* perdant non détecté : 0 |
| CK-05 | pannes | Restaurations échouées (p) | terminé | OK | gain φ/K* : -19.1 % à p = 0 ; 20.6 % à p = 0,5 ; 48.8 % à p = 1 ; écart modèle à p = 0 : -48.7 s |
| CK-06 | pannes | Coûts de reprise ε et δ | terminé | OK | gain Young entre 35.0 et 54.8 % selon ε et δ |
| CK-07 | pannes | Pannes pendant la sauvegarde | terminé | OK | jusqu'à 62 % des sauvegardes perdues (η = 0.1, φc = 10.0 s) |
| CK-08 | pannes | Pannes non exponentielles (Weibull) | terminé | OK | gain Young selon la forme des pannes (même MTBF de 20 s) : k=0.5 → 31.1 % ; k=1.0 → 44.1 % ; k=3.0 → 82.6 % |
| CK-09 | validation | Granularité de la tâche | terminé | OK | temps Young de 42.7 s (15 unités) à 42.4 s (240 unités) |
| CK-10 | validation | Validité du modèle analytique H(K) | terminé | OK | écart ≤ 10 % pour 13/20 configurations ; pire écart -86 % (η = 0.1, p = 0.0) |
| CK-11 | analyse | Carte de rentabilité du checkpoint | terminé | OK | avec φc = 0,5 s, le checkpoint fait gagner plus de 5 % dès que η·w ≥ 0.17 (tâche ≥ 0.17 × MTBF) ; pour une tâche de 30 s il faut un MTBF de moins de 180 s |
| GC-01 | mesure | Coût réel de sauvegarde et de restauration de l'état GP | terminé | OK | population 40 : état de 13.7 Ko, sauvegarde 9.69 ms + transfert 100 Mbit/s 1.12 ms → φc réaliste ≈ 10.8 ms (0,5 s dans l'article) |
| GC-02 | normal | GP checkpointé sans panne | terminé | RÉUSSI | sans panne, une sauvegarde par génération coûte 79.7 ± 0.9 % ; loi identique : oui |
| GC-03 | validation | Exactitude de la reprise de GP | terminé | RÉUSSI | loi identique 180/180, θ identique 180/180, 861 rollbacks et 1796 redémarrages exercés |
| GC-04 | pannes | GP sous pannes : configuration de référence | terminé | OK | Young : temps 24.8 ± 11.6 %, recalculs 72.9 ± 28.9 % ; par génération : temps -15.8 ± 12.2 % (300 runs) |
| GC-05 | pannes | GP sous pannes : taux de panne et distribution | terminé | OK | gain en temps (Young) : η=0.01 → -0.4 ± 1.4 % ; η=0.05 → 24.8 ± 11.6 % ; η=0.2 → 89.1 ± 39.7 % |
| GC-06 | pannes | GP sous pannes : durée de l'optimisation | terminé | OK | gain en temps (Young), tâche GP complète : 8 s → 0.2 ± 3.3 % ; 15 s → 19.0 ± 5.9 % ; 30 s → 45.4 ± 7.7 % ; 45 s → 65.5 ± 10.4 % |
| GC-07 | pannes | GP sous pannes : restaurations échouées | terminé | OK | gain en temps (Young) : p=0.0 → -13.4 ± 12.2 % ; p=0.5 → 9.4 ± 12.8 % ; p=0.9 → 24.8 ± 11.6 % ; p=1.0 → 27.1 ± 11.8 % |
| GC-08 | pannes | GP sous pannes : coût de sauvegarde | terminé | OK | gain en temps (Young) : φc=0.1 s → 33.2 ± 12.6 % ; φc=0.5 s → 24.8 ± 11.6 % ; φc=2.0 s → 10.2 ± 10.6 % ; φc=5.0 s → -6.6 ± 10.2 % |
| GC-09 | pannes | Checkpoint contre redondance | terminé | OK | temps : Young 24.8 ± 11.6 %, secours à chaud 40.4 ± 12.7 %, réplication 30.8 ± 11.4 % ; CVM·s : Young 15.9 contre 25.3 (secours) et 29.3 (réplication) |
| GC-10 | pannes | Effet du checkpoint sur la commande en boucle fermée | terminé | OK | η = 0.05 : erreur de suivi supplémentaire due au délai de déploiement 9.85 ± 3.84 sans checkpoint, 7.44 ± 3.13 avec (gain 24.4 ± 12.7 %) |
| GC-11 | pannes | Ré-optimisation après un changement du procédé | terminé | OK | après un changement du procédé : temps jusqu'à la nouvelle loi 18.2 ± 9.4 %, erreur de suivi 18.1 ± 14.3 % grâce au checkpoint ; loi identique 300/300 ; 9 nouvelles lois instables à long terme |
| AR-01 | réplication | Génération de la loi (Table 3) | terminé | ÉCART | 1/3 valeurs de l'article reproduites à la précision publiée, 1 à moins de 1 %, 1 en écart |
| AR-02 | réplication | Performance nominale (Table 4, Fig. 11) | terminé | REPRODUIT (≤ 1 %) | 16/21 valeurs de l'article reproduites à la précision publiée, 5 à moins de 1 %, 0 en écart |
| AR-03 | réplication | Perturbation à 6 s (Table 5, Fig. 12) | terminé | REPRODUIT | 9/9 valeurs de l'article reproduites à la précision publiée, 0 à moins de 1 %, 0 en écart |
| AR-04 | réplication | Bruit de mesure 10 % (Table 6, Fig. 13) | terminé | REPRODUIT | 18/18 valeurs de l'article reproduites à la précision publiée, 0 à moins de 1 %, 0 en écart |
| AR-05 | réplication | Avec et sans checkpoint (Table 7, Fig. 14) | terminé | REPRODUIT | 5/5 valeurs de l'article reproduites à la précision publiée, 0 à moins de 1 %, 0 en écart |
| AR-06 | réplication | Taux de panne (Table 8, Fig. 15) | terminé | REPRODUIT | 15/15 valeurs de l'article reproduites à la précision publiée, 0 à moins de 1 %, 0 en écart |
| AR-07 | réplication | Coût de sauvegarde (Table 9, Fig. 16) | terminé | REPRODUIT | 25/25 valeurs de l'article reproduites à la précision publiée, 0 à moins de 1 %, 0 en écart |
| AR-08 | réplication | Fiabilité de la restauration (Table 10, Fig. 17) | terminé | REPRODUIT | 20/20 valeurs de l'article reproduites à la précision publiée, 0 à moins de 1 %, 0 en écart |
| AR-09 | réplication | Modèle contre Monte-Carlo (Table 11, Fig. 18) | terminé | REPRODUIT | 12/12 valeurs de l'article reproduites à la précision publiée, 0 à moins de 1 %, 0 en écart |
| A-01 | référence | Ligne de base : GP standard de l'article | terminé | OK | GP standard : θ médian 0.1079, moyen 0.1191 ± 0.0131 ; PID-DE 0.0779 ± 0.0000 (30 graines) |
| A-02 | validation | Non-régression du GP standard | terminé | OK | GP standard inchangé : fabrique 30/30, moteur hybride sans enrichissement 30/30 graines identiques |
| A-03 | référence | Constitution de la base de cas (SVM) | terminé | OK | 20 cas stockés (41 Ko) ; distance au procédé nominal de 0.114 à 0.325 |
| B-01 | qualité | Qualité nominale des lois par variante (ablation) | terminé | OK | meilleur θ médian : GP-MCR (0.0899, -16.7 % vs GP 0.1079) |
| B-02 | qualité | Convergence à budget d'évaluations égal | terminé | OK | à budget égal (3000 évaluations) : meilleur GP-CR θ médian 0.0813 (-9.5 % vs GP) ; cible θ* = 0.1079 atteinte par GP 29/30 |
| B-03 | qualité | Fiabilité : dispersion entre exécutions et pire cas | terminé | OK | dispersion plus faible que GP (écart interquartile et 90ᵉ centile) : GP-M, GP-C, GP-MC, GP-CR, GP-MCR |
| B-04 | qualité | Sensibilité aux hyperparamètres des variantes | terminé | OK | conclusion indépendante du réglage pour 3/5 paramètres (rl_epsilon, cbl_k, cbl_fraction) |
| B-05 | qualité | Effet du budget de calcul | terminé | OK | budget à partir duquel la variante bat GP : GP-M 500, GP-R 4000, GP-C 500, GP-MCR 500 |
| B-06 | qualité | Complexité des lois (bloat) et lisibilité | terminé | OK | taille médiane des lois : GP 10 nœuds ; aussi courtes et meilleures : GP-M, GP-C |
| C-01 | robustesse | Robustesse au bruit de mesure | terminé | À DISCUTER | IAE sous bruit 0,1 / IAE sans bruit : GP 1.05 ; dégradation > GP +10 % : GP-MR |
| C-02 | robustesse | Rejet de perturbation | terminé | OK | choc 0,5 : temps de retour médian GP 15.00 s ; plus lent que GP : aucune variante |
| C-03 | robustesse | Tolérance au retard réseau de l'edge | terminé | À DISCUTER | lois instables à 200 ms : GP 0 % ; plus que GP : GP-M, GP-R, GP-C, GP-MR, GP-MC, GP-CR, GP-MCR |
| C-04 | robustesse | Sensibilité aux variations du procédé | terminé | OK | θ relatif médian hors nominal : GP ×1.04 ; plus sensibles que GP : aucune variante |
| C-05 | robustesse | Stabilité sur un horizon long | terminé | À DISCUTER | lois stables sur 200 s : GP 100 % ; moins que GP : GP-R, GP-MR |
| C-06 | robustesse | Généralité sur d'autres procédés | terminé | À DISCUTER | meilleure configuration par procédé : Moteur à courant continu GP-M, Procédé instable GP-MR, Réservoir non linéaire GP-R |
| D-01 | ré-optimisation | Ré-optimisation après un changement du procédé | terminé | OK | plus rapide jusqu'à la cible : GP-MC (cas), 245 évaluations contre 2928 pour GP à froid (+92 %) |
| D-02 | ré-optimisation | Proximité des cas et transfert négatif | terminé | OK | transfert négatif significatif : aucun ; C n'apporte plus rien à partir de k × 1.1 |
| D-03 | ré-optimisation | Taille de la base de cas | terminé | OK | θ final médian : 0 cas 0.1754 → 20 cas 0.1697 ; évaluations jusqu'à la cible 2928 → 762 |
| D-04 | ré-optimisation | Cycle complet en ligne : déclenchement, ré-optimisation, remplacement | terminé | OK | erreur de suivi cumulée médiane : GP 31.22, meilleure GP-CR 28.19 ; nouvelle loi acceptée GP 29/30 |
| D-05 | ré-optimisation | Sensibilité du déclencheur de la ré-optimisation | terminé | À DISCUTER | réglage de D-04 (W = 200 pas, τ = 0.2) : détection 30/30 en 10.0 s (médiane), fausses alertes sous bruit 30/30 ; réglages sans fausse alerte et à détection complète sous bruit : 0/9 |
| E-01 | validation | Exactitude de la reprise par variante | terminé | OK | reprise exacte : 160/160 runs (loi, θ et évaluations identiques) |
| E-02 | mesure | Taille et coût de l'état sauvegardé | terminé | OK | état GP 16 Ko ; ajout des variantes au plus 0.8 Ko (GP-MCR) ; restauration ≤ 16 ms |
| E-03 | pannes | Gain du checkpoint sous pannes par variante | terminé | OK | gain de temps CVM (Young) : GP 21.5 ± 20.5 % ; significatif pour 8/8 configurations |
| E-04 | pannes | Ré-optimisation sous pannes | terminé | OK | ré-optimisation sous pannes avec checkpoint : GP 14.9 s (médiane) ; plus rapides : GP-R, GP-MC |
| F-01 | mesure | Coût de calcul des variantes | terminé | OK | coût médian GP 785 évaluations (9.8 s CVM) ; au-delà de ×2 : GP-MCR |
| F-02 | décision | Comparaison statistique avec GP | terminé | OK | critères où la variante bat GP (Holm, α = 0.05) : GP-M 0/4, GP-R 0/4, GP-C 2/4, GP-MR 0/4, GP-MC 2/4, GP-CR 4/4, GP-MCR 2/4 |
| F-03 | décision | Synthèse multicritère et choix de la solution | terminé | DÉCISION | solution retenue : GP-CR — GP-CR obtient le meilleur score parmi les variantes admissibles (0.97). |

---

## GP-01 — Génération et performance nominale des lois

- **Domaine / cas** : Article — GP (génération des lois) / normal
- **But** : Vérifier que GP produit, pour chaque graine, une loi exécutable, et situer sa qualité (précision, effort) face au PID de référence et au PID optimisé par évolution différentielle (PID-DE), sur 30 graines.
- **Mesures** : θ, IAE, ISE, dépassement, temps de réponse, erreur finale, énergie ∫σ², |σ| max, chatter ; loi médiane
- **Origine** : article (Tables 3-4), étendu à 30 graines
- **Profil** : complet · durée 43.0 s · 2026-12-19T12:50:24
- **Verdict** : OK

**Résultat clé** : θ GP 0.1191 ± 0.0131 contre PID-DE 0.0779 ± 0.0000 (30 graines)

Moyenne ± IC95 sur 30 graines (les lois de l'article sont uniques : IC = 0).

| Loi | θ | IAE | Dépassement (%) | Temps de réponse (s) | Erreur finale | Énergie ∫σ² | Chatter |
|---|---|---|---|---|---|---|---|
| GP | 0.1191 ± 0.0131 | 1.93 ± 0.28 | 14.73 ± 5.00 | 6.27 ± 1.80 | 0.1170 ± 0.0325 | 31.50 ± 2.53 | 1.52 ± 1.50 |
| PID-DE | 0.0779 ± 0.0000 | 0.67 ± 0.01 | 0.45 ± 0.26 | 5.38 ± 0.19 | 0.0052 ± 0.0006 | 43.88 ± 0.22 | 1.17 ± 0.02 |
| PID article | 0.0792 ± 0.0000 | 0.78 ± 0.00 | 9.39 ± 0.00 | 6.05 ± 0.00 | 0.0061 ± 0.0000 | 43.08 ± 0.00 | 1.17 ± 0.00 |
| PID-DE article | 0.0779 ± 0.0000 | 0.67 ± 0.00 | 0.36 ± 0.00 | 5.30 ± 0.00 | 0.0049 ± 0.0000 | 43.75 ± 0.00 | 1.16 ± 0.00 |
| GP article (21) | 0.0876 ± 0.0000 | 1.17 ± 0.00 | 16.30 ± 0.00 | — | 0.0469 ± 0.0000 | 35.67 ± 0.00 | 0.81 ± 0.00 |

Loi GP médiane : `(tan((α0 + e)) + (exp(e) - (α0 + sin((α0 × α1)))))`

Loi PID-DE médiane : `(((7.3 × e) + (2.74 × ∫e)) + (3.44 × ė))`

## Graphiques

![indicateurs_nominaux.png](GP-01/indicateurs_nominaux.png)
![reponses_indicielles.png](GP-01/reponses_indicielles.png)

## GP-02 — Convergence et budget de recherche

- **Domaine / cas** : Article — GP (génération des lois) / normal
- **But** : Comprendre la dispersion des lois GP : courbe de convergence de θ par génération, nombre de générations réellement effectuées et raison d'arrêt (stagnation, cible, budget).
- **Mesures** : θ(génération) moyen ± IC95, générations effectuées, raisons d'arrêt
- **Origine** : nouveau
- **Profil** : complet · durée 0.0 s · 2026-12-12T07:25:45
- **Verdict** : OK

**Résultat clé** : arrêt après 19.5 ± 4.0 générations sur 50 prévues ; stagnation : 30

| Raison d'arrêt | Runs |
|---|---|
| stagnation | 30 |

Générations effectuées : 19.5 ± 4.0 (maximum 50).

## Graphiques

![convergence.png](GP-02/convergence.png)

## GP-03 — Variantes de GP

- **Domaine / cas** : Article — GP (génération des lois) / normal
- **But** : Mesurer l'effet de la configuration de GP (sélection par roulette ou tournoi, feuilles ∫e et de/dt) pour savoir si les limites observées viennent de GP ou de sa configuration.
- **Mesures** : θ, erreur finale, IAE, énergie
- **Origine** : nouveau
- **Profil** : complet · durée 75.7 s · 2026-12-12T07:27:02
- **Verdict** : OK

**Résultat clé** : meilleure variante : tournoi + ∫e, de/dt (θ 0.1001 ± 0.0071, erreur finale 0.0809 ± 0.0315)

| Variante | theta | steady_error | iae | energy |
|---|---|---|---|---|
| roulette | 0.1191 ± 0.0131 | 0.1170 ± 0.0325 | 1.9349 ± 0.2798 | 31.5027 ± 2.5333 |
| tournoi | 0.1094 ± 0.0093 | 0.1216 ± 0.0342 | 1.7698 ± 0.2572 | 31.9452 ± 2.4942 |
| roulette + ∫e, de/dt | 0.1186 ± 0.0113 | 0.1037 ± 0.0354 | 1.8229 ± 0.2794 | 33.1313 ± 2.9767 |
| tournoi + ∫e, de/dt | 0.1001 ± 0.0071 | 0.0809 ± 0.0315 | 1.4675 ± 0.2262 | 34.1576 ± 2.3624 |

## Graphiques

![variantes.png](GP-03/variantes.png)

## GP-04 — Robustesse au bruit de mesure

- **Domaine / cas** : Article — GP (génération des lois) / normal
- **But** : Mesurer la sensibilité de chaque loi à un bruit de mesure croissant, en particulier l'agitation de la commande (usure des actionneurs), argument principal en faveur de GP.
- **Mesures** : IAE, énergie, chatter, erreur finale pour un bruit de 0 ; 0,02 ; 0,05 ; 0,1
- **Origine** : article (Table 6), étendu
- **Profil** : complet · durée 8.0 s · 2026-12-12T07:27:11
- **Verdict** : OK

**Résultat clé** : chatter à bruit 0,1 : GP 7.4 ± 0.8, PID-DE 268.4 ± 1.5

| Loi | Bruit | iae | energy | chatter | steady_error |
|---|---|---|---|---|---|
| GP | 0.0 | 1.935 ± 0.280 | 31.503 ± 2.533 | 1.521 ± 1.499 | 0.117 ± 0.032 |
| GP | 0.02 | 2.009 ± 0.085 | 32.734 ± 2.310 | 2.346 ± 0.373 | 0.125 ± 0.009 |
| GP | 0.05 | 2.465 ± 0.231 | 49.219 ± 8.011 | 5.447 ± 0.897 | 0.197 ± 0.040 |
| GP | 0.1 | 2.487 ± 0.218 | 45.816 ± 6.607 | 7.366 ± 0.807 | 0.185 ± 0.034 |
| PID-DE | 0.0 | 0.673 ± 0.012 | 43.879 ± 0.225 | 1.170 ± 0.015 | 0.005 ± 0.001 |
| PID-DE | 0.02 | 0.685 ± 0.003 | 86.223 ± 0.390 | 53.782 ± 0.302 | 0.007 ± 0.000 |
| PID-DE | 0.05 | 0.733 ± 0.003 | 308.614 ± 2.453 | 134.226 ± 0.769 | 0.016 ± 0.000 |
| PID-DE | 0.1 | 0.847 ± 0.003 | 1102.932 ± 9.887 | 268.400 ± 1.548 | 0.031 ± 0.001 |
| PID article | 0.0 | 0.779 ± 0.000 | 43.079 ± 0.000 | 1.168 ± 0.000 | 0.006 ± 0.000 |
| PID article | 0.02 | 0.788 ± 0.004 | 65.311 ± 1.108 | 39.430 ± 1.204 | 0.007 ± 0.001 |
| PID article | 0.05 | 0.822 ± 0.010 | 182.128 ± 6.990 | 98.381 ± 3.068 | 0.014 ± 0.002 |
| PID article | 0.1 | 0.911 ± 0.018 | 599.411 ± 28.136 | 196.703 ± 6.170 | 0.027 ± 0.004 |
| PID-DE article | 0.0 | 0.668 ± 0.000 | 43.750 ± 0.000 | 1.158 ± 0.000 | 0.005 ± 0.000 |
| PID-DE article | 0.02 | 0.681 ± 0.004 | 85.678 ± 2.012 | 53.537 ± 1.632 | 0.007 ± 0.001 |
| PID-DE article | 0.05 | 0.729 ± 0.008 | 305.880 ± 12.831 | 133.621 ± 4.162 | 0.015 ± 0.002 |
| PID-DE article | 0.1 | 0.844 ± 0.013 | 1092.381 ± 51.805 | 267.190 ± 8.377 | 0.031 ± 0.003 |
| GP article (21) | 0.0 | 1.174 ± 0.000 | 35.668 ± 0.000 | 0.808 ± 0.000 | 0.047 ± 0.000 |
| GP article (21) | 0.02 | 1.177 ± 0.005 | 35.708 ± 0.043 | 2.156 ± 0.057 | 0.047 ± 0.001 |
| GP article (21) | 0.05 | 1.171 ± 0.012 | 35.979 ± 0.110 | 4.429 ± 0.125 | 0.046 ± 0.002 |
| GP article (21) | 0.1 | 1.157 ± 0.022 | 37.035 ± 0.230 | 8.194 ± 0.244 | 0.041 ± 0.005 |

## Graphiques

![indicateurs.png](GP-04/indicateurs.png)

## GP-05 — Rejet de perturbation

- **Domaine / cas** : Article — GP (génération des lois) / normal
- **But** : Mesurer la capacité de chaque loi à revenir à la consigne après un choc sur la position en régime établi (point faible attendu d'une loi sans action intégrale).
- **Mesures** : temps de retour dans la bande des 5 %, écart maximal, IAE après le choc (chocs 0,2 ; 0,5 ; 1)
- **Origine** : article (Table 5), étendu
- **Profil** : complet · durée 4.5 s · 2026-12-12T07:27:18
- **Verdict** : OK

**Résultat clé** : choc 0,5 à t = 10 s : récupération GP 12.51 ± 1.64 s, PID-DE 1.20 ± 0.01 s

| Loi | Choc | recovery_time | peak_deviation | iae_after |
|---|---|---|---|---|
| GP | 0.2 | 12.158 ± 1.889 | 0.391 ± 0.305 | 2.687 ± 1.970 |
| GP | 0.5 | 12.515 ± 1.645 | 0.704 ± 0.277 | 3.609 ± 1.989 |
| GP | 1.0 | 12.798 ± 1.441 | 1.349 ± 0.345 | 4.726 ± 1.848 |
| PID-DE | 0.2 | 0.945 ± 0.005 | 0.196 ± 0.001 | 0.087 ± 0.002 |
| PID-DE | 0.5 | 1.195 ± 0.005 | 0.496 ± 0.001 | 0.207 ± 0.001 |
| PID-DE | 1.0 | 1.502 ± 0.007 | 0.996 ± 0.001 | 0.467 ± 0.002 |
| PID article | 0.2 | 1.150 ± 0.000 | 0.195 ± 0.000 | 0.122 ± 0.000 |
| PID article | 0.5 | 2.000 ± 0.000 | 0.495 ± 0.000 | 0.298 ± 0.000 |
| PID article | 1.0 | 2.300 ± 0.000 | 0.995 ± 0.000 | 0.586 ± 0.000 |
| PID-DE article | 0.2 | 0.950 ± 0.000 | 0.196 ± 0.000 | 0.086 ± 0.000 |
| PID-DE article | 0.5 | 1.200 ± 0.000 | 0.496 ± 0.000 | 0.207 ± 0.000 |
| PID-DE article | 1.0 | 1.500 ± 0.000 | 0.996 ± 0.000 | 0.467 ± 0.000 |
| GP article (21) | 0.2 | 2.400 ± 0.000 | 0.153 ± 0.000 | 0.756 ± 0.000 |
| GP article (21) | 0.5 | 4.800 ± 0.000 | 0.453 ± 0.000 | 0.946 ± 0.000 |
| GP article (21) | 1.0 | 5.550 ± 0.000 | 0.953 ± 0.000 | 1.576 ± 0.000 |

## Graphiques

![indicateurs.png](GP-05/indicateurs.png)

## GP-06 — Comparaison équitable GP / PID

- **Domaine / cas** : Article — GP (génération des lois) / normal
- **But** : Rendre la comparaison défendable : saturer les PID dans la plage de la loi GP, filtrer leur dérivée, et initialiser GP avec la loi PID-DE pour voir si GP peut l'améliorer.
- **Mesures** : θ, IAE, dépassement, erreur finale, énergie ; chatter et énergie sous bruit 0,1
- **Origine** : nouveau
- **Profil** : complet · durée 46.3 s · 2026-12-12T07:28:05
- **Verdict** : OK

**Résultat clé** : θ : GP initialisé avec PID-DE 0.0779 ± 0.0000 (≤ PID-DE pour 30/30 graines) ; chatter sous bruit : PID-DE 267 → 40 (saturé + filtré), GP 7

Saturation ±3.72 : borne de la loi GP (21). Dérivée filtrée : passe-bas du 1er ordre, constante de temps 0.1 s. Les PID saturés sont ré-optimisés par évolution différentielle dans ces conditions. Bruit de mesure 0,1 : moyenne sur 20 graines.

| Loi | θ | IAE | Dépassement (%) | Erreur finale | Énergie | Chatter (bruit 0,1) | Énergie (bruit 0,1) |
|---|---|---|---|---|---|---|---|
| PID-DE (article, non saturé) | 0.0779 ± 0.0000 | 0.67 ± 0.00 | 0.36 ± 0.00 | 0.0049 ± 0.0000 | 43.75 ± 0.00 | 267.19 ± 0.00 | 1092.38 ± 0.00 |
| PID-DE saturé ±3.72 | 0.0821 ± 0.0000 | 0.79 ± 0.00 | 0.80 ± 0.05 | 0.0070 ± 0.0001 | 38.83 ± 0.01 | 72.45 ± 0.02 | 113.99 ± 0.04 |
| PID-DE saturé ±3.72 + dérivée filtrée | 0.0826 ± 0.0000 | 0.70 ± 0.00 | 1.37 ± 0.10 | 0.0011 ± 0.0000 | 39.48 ± 0.02 | 40.17 ± 0.04 | 69.73 ± 0.09 |
| GP | 0.1191 ± 0.0131 | 1.93 ± 0.28 | 14.73 ± 5.00 | 0.1170 ± 0.0325 | 31.50 ± 2.53 | 7.37 ± 3.53 | 45.82 ± 27.41 |
| GP initialisé avec PID-DE | 0.0779 ± 0.0000 | 0.67 ± 0.00 | 0.36 ± 0.00 | 0.0049 ± 0.0000 | 43.75 ± 0.00 | 267.19 ± 0.00 | 1092.38 ± 0.00 |

## Graphiques

![variantes.png](GP-06/variantes.png)

## GP-07 — Sensibilité aux variations du procédé

- **Domaine / cas** : Article — GP (génération des lois) / normal
- **But** : Mesurer la dégradation d'une loi apprise sur le procédé nominal quand le procédé change (masse, raideur, amortissement), pour justifier la ré-optimisation de la loi par GP (testée en GC-11).
- **Mesures** : θ, IAE, erreur finale, divergences selon m, k et c
- **Origine** : nouveau
- **Profil** : complet · durée 4.7 s · 2026-12-12T07:28:11
- **Verdict** : OK

**Résultat clé** : raideur doublée (k × 2) : θ dégradé de 177.7 ± 14.6 % pour GP, 124.2 ± 0.2 % pour PID-DE

Lois de GP-01 (30 GP, 30 PID-DE) et lois de l'article, apprises sur le procédé nominal (m = 1, k = 2, c = 0,3) et appliquées sans ré-optimisation au procédé modifié. Dégradation = (θ modifié − θ nominal) / θ nominal.

| Loi | Procédé | θ | Dégradation de θ (%) | IAE | Erreur finale | Divergences |
|---|---|---|---|---|---|---|
| GP | nominal | 0.1191 ± 0.0131 | 0.0 ± 0.0 | 1.93 ± 0.28 | 0.1170 ± 0.0325 | 0 |
| GP | m × 0,5 | 0.1000 ± 0.0104 | -15.6 ± 2.6 | 1.70 ± 0.29 | 0.1217 ± 0.0342 | 0 |
| GP | m × 2 | 0.1603 ± 0.0198 | 34.4 ± 7.5 | 2.54 ± 0.32 | 0.1657 ± 0.0564 | 0 |
| GP | k × 0,5 | 3.4712 ± 3.6535 | 2164.3 ± 2044.4 | 9.02 ± 4.22 | 1.3019 ± 0.9486 | 0 |
| GP | k × 2 | 0.3293 ± 0.0368 | 177.7 ± 14.6 | 5.04 ± 0.39 | 0.4881 ± 0.0426 | 0 |
| GP | c × 0,33 | 0.1416 ± 0.0279 | 13.9 ± 9.5 | 2.23 ± 0.41 | 0.1599 ± 0.0581 | 0 |
| GP | c × 2 | 0.1138 ± 0.0099 | -2.9 ± 3.2 | 1.84 ± 0.27 | 0.1113 ± 0.0308 | 0 |
| PID-DE | nominal | 0.0779 ± 0.0000 | 0.0 ± 0.0 | 0.67 ± 0.01 | 0.0052 ± 0.0006 | 0 |
| PID-DE | m × 0,5 | 0.0696 ± 0.0001 | -10.7 ± 0.1 | 0.67 ± 0.01 | 0.0048 ± 0.0006 | 0 |
| PID-DE | m × 2 | 0.0990 ± 0.0003 | 27.1 ± 0.4 | 0.97 ± 0.00 | 0.0065 ± 0.0006 | 0 |
| PID-DE | k × 0,5 | 0.0530 ± 0.0001 | -32.0 ± 0.1 | 0.59 ± 0.01 | 0.0013 ± 0.0001 | 0 |
| PID-DE | k × 2 | 0.1747 ± 0.0001 | 124.2 ± 0.2 | 1.33 ± 0.02 | 0.0269 ± 0.0017 | 0 |
| PID-DE | c × 0,33 | 0.0777 ± 0.0001 | -0.3 ± 0.0 | 0.68 ± 0.01 | 0.0057 ± 0.0006 | 0 |
| PID-DE | c × 2 | 0.0787 ± 0.0000 | 1.0 ± 0.0 | 0.67 ± 0.01 | 0.0045 ± 0.0006 | 0 |
| PID article | nominal | 0.0792 ± 0.0000 | 0.0 ± 0.0 | 0.78 ± 0.00 | 0.0061 ± 0.0000 | 0 |
| PID article | m × 0,5 | 0.0679 ± 0.0000 | -14.3 ± 0.0 | 0.70 ± 0.00 | 0.0057 ± 0.0000 | 0 |
| PID article | m × 2 | 0.1091 ± 0.0000 | 37.8 ± 0.0 | 1.29 ± 0.00 | 0.0150 ± 0.0000 | 0 |
| PID article | k × 0,5 | 0.0554 ± 0.0000 | -30.1 ± 0.0 | 0.65 ± 0.00 | 0.0001 ± 0.0000 | 0 |
| PID article | k × 2 | 0.1752 ± 0.0000 | 121.1 ± 0.0 | 1.38 ± 0.00 | 0.0277 ± 0.0000 | 0 |
| PID article | c × 0,33 | 0.0799 ± 0.0000 | 0.8 ± 0.0 | 0.81 ± 0.00 | 0.0066 ± 0.0000 | 0 |
| PID article | c × 2 | 0.0791 ± 0.0000 | -0.1 ± 0.0 | 0.74 ± 0.00 | 0.0054 ± 0.0000 | 0 |
| PID-DE article | nominal | 0.0779 ± 0.0000 | 0.0 ± 0.0 | 0.67 ± 0.00 | 0.0049 ± 0.0000 | 0 |
| PID-DE article | m × 0,5 | 0.0696 ± 0.0000 | -10.7 ± 0.0 | 0.67 ± 0.00 | 0.0045 ± 0.0000 | 0 |
| PID-DE article | m × 2 | 0.0990 ± 0.0000 | 27.1 ± 0.0 | 0.97 ± 0.00 | 0.0062 ± 0.0000 | 0 |
| PID-DE article | k × 0,5 | 0.0529 ± 0.0000 | -32.0 ± 0.0 | 0.59 ± 0.00 | 0.0013 ± 0.0000 | 0 |
| PID-DE article | k × 2 | 0.1747 ± 0.0000 | 124.3 ± 0.0 | 1.32 ± 0.00 | 0.0261 ± 0.0000 | 0 |
| PID-DE article | c × 0,33 | 0.0777 ± 0.0000 | -0.3 ± 0.0 | 0.68 ± 0.00 | 0.0054 ± 0.0000 | 0 |
| PID-DE article | c × 2 | 0.0787 ± 0.0000 | 1.0 ± 0.0 | 0.67 ± 0.00 | 0.0042 ± 0.0000 | 0 |
| GP article (21) | nominal | 0.0876 ± 0.0000 | 0.0 ± 0.0 | 1.17 ± 0.00 | 0.0469 ± 0.0000 | 0 |
| GP article (21) | m × 0,5 | 0.0736 ± 0.0000 | -16.0 ± 0.0 | 0.93 ± 0.00 | 0.0468 ± 0.0000 | 0 |
| GP article (21) | m × 2 | 0.1134 ± 0.0000 | 29.4 ± 0.0 | 1.63 ± 0.00 | 0.0516 ± 0.0000 | 0 |
| GP article (21) | k × 0,5 | 0.8622 ± 0.0000 | 884.0 ± 0.0 | 6.68 ± 0.00 | 0.1787 ± 0.0000 | 0 |
| GP article (21) | k × 2 | 0.2044 ± 0.0000 | 133.3 ± 0.0 | 3.38 ± 0.00 | 0.3065 ± 0.0000 | 0 |
| GP article (21) | c × 0,33 | 0.0898 ± 0.0000 | 2.5 ± 0.0 | 1.25 ± 0.00 | 0.0470 ± 0.0000 | 0 |
| GP article (21) | c × 2 | 0.0882 ± 0.0000 | 0.7 ± 0.0 | 1.13 ± 0.00 | 0.0468 ± 0.0000 | 0 |

## Graphiques

![indicateurs.png](GP-07/indicateurs.png)

## GP-08 — Effet du retard réseau de l'edge

- **Domaine / cas** : Article — GP (génération des lois) / normal
- **But** : Mesurer la tolérance de chaque loi au retard aller-retour entre le plant et le serveur edge (0 à 400 ms), qui s'ajoute à la boucle de commande à distance.
- **Mesures** : θ, IAE, dépassement, chatter, divergences selon le retard
- **Origine** : nouveau
- **Profil** : complet · durée 4.5 s · 2026-12-12T07:28:17
- **Verdict** : OK

**Résultat clé** : retard 200 ms : IAE GP 3.86 ± 2.04, PID-DE 9.95 ± 1.37 ; instables à 400 ms : GP 4/30, PID-DE 30/30

Retard aller-retour entre le plant et la CVM (pas de 0,05 s), simulation de 15 s. Une loi est comptée instable si la simulation diverge ou si l'IAE dépasse 50.

| Loi | Retard (ms) | θ | IAE | Dépassement (%) | Chatter | Instables |
|---|---|---|---|---|---|---|
| GP | 0 | 0.0978 ± 0.0117 | 2.51 ± 0.43 | 14.73 ± 5.00 | 1.38 ± 1.49 | 0 |
| GP | 50 | 0.2610 ± 0.3153 | 3.27 ± 1.57 | 23.67 ± 16.97 | 2.90 ± 3.27 | 0 |
| GP | 100 | 0.2162 ± 0.2174 | 3.20 ± 1.14 | 23.40 ± 13.41 | 3.98 ± 6.08 | 0 |
| GP | 200 | 0.3898 ± 0.5264 | 3.86 ± 2.04 | 32.75 ± 23.64 | 4.06 ± 4.99 | 0 |
| GP | 400 | 1.1882 ± 0.6576 | 8.25 ± 3.04 | 98.40 ± 59.42 | 15.55 ± 9.86 | 4 |
| PID-DE | 0 | 0.0652 ± 0.0000 | 0.68 ± 0.01 | 0.45 ± 0.26 | 0.78 ± 0.01 | 0 |
| PID-DE | 50 | 0.0698 ± 0.0001 | 0.69 ± 0.01 | 2.12 ± 0.42 | 0.98 ± 0.02 | 0 |
| PID-DE | 100 | 0.0783 ± 0.0004 | 0.75 ± 0.01 | 10.41 ± 0.66 | 1.51 ± 0.03 | 0 |
| PID-DE | 200 | 2.5685 ± 1.0102 | 9.95 ± 1.37 | 153.05 ± 29.17 | 44.36 ± 5.78 | 0 |
| PID-DE | 400 | — | — | — | — | 30 |
| PID article | 0 | 0.0661 ± 0.0000 | 0.79 ± 0.00 | 9.39 ± 0.00 | 0.78 ± 0.00 | 0 |
| PID article | 50 | 0.0712 ± 0.0000 | 0.84 ± 0.00 | 14.65 ± 0.00 | 0.98 ± 0.00 | 0 |
| PID article | 100 | 0.0803 ± 0.0000 | 0.94 ± 0.00 | 24.46 ± 0.00 | 1.43 ± 0.00 | 0 |
| PID article | 200 | 0.4542 ± 0.0000 | 5.96 ± 0.00 | 61.28 ± 0.00 | 14.74 ± 0.00 | 0 |
| PID article | 400 | — | — | — | — | 1 |
| PID-DE article | 0 | 0.0652 ± 0.0000 | 0.68 ± 0.00 | 0.36 ± 0.00 | 0.77 ± 0.00 | 0 |
| PID-DE article | 50 | 0.0698 ± 0.0000 | 0.69 ± 0.00 | 2.06 ± 0.00 | 0.97 ± 0.00 | 0 |
| PID-DE article | 100 | 0.0780 ± 0.0000 | 0.74 ± 0.00 | 10.29 ± 0.00 | 1.48 ± 0.00 | 0 |
| PID-DE article | 200 | 1.6175 ± 0.0000 | 8.68 ± 0.00 | 125.67 ± 0.00 | 38.86 ± 0.00 | 0 |
| PID-DE article | 400 | — | — | — | — | 1 |
| GP article (21) | 0 | 0.0713 ± 0.0000 | 1.41 ± 0.00 | 16.30 ± 0.00 | 0.54 ± 0.00 | 0 |
| GP article (21) | 50 | 0.0740 ± 0.0000 | 1.44 ± 0.00 | 18.72 ± 0.00 | 0.56 ± 0.00 | 0 |
| GP article (21) | 100 | 0.0775 ± 0.0000 | 1.50 ± 0.00 | 22.34 ± 0.00 | 0.61 ± 0.00 | 0 |
| GP article (21) | 200 | 0.0895 ± 0.0000 | 1.72 ± 0.00 | 36.56 ± 0.00 | 0.79 ± 0.00 | 0 |
| GP article (21) | 400 | 1.4482 ± 0.0000 | 15.44 ± 0.00 | 181.42 ± 0.00 | 5.55 ± 0.00 | 0 |

## Graphiques

![indicateurs.png](GP-08/indicateurs.png)

## GP-09 — Généralité sur d'autres procédés

- **Domaine / cas** : Article — GP (génération des lois) / normal
- **But** : Vérifier que les constats faits sur le bras robotisé valent pour d'autres procédés : moteur à courant continu, procédé instable, réservoir non linéaire (GP contre PID-DE).
- **Mesures** : θ, IAE, dépassement, erreur finale, énergie, chatter sous bruit 0,05, divergences
- **Origine** : nouveau
- **Profil** : complet · durée 67.0 s · 2026-12-12T07:29:26
- **Verdict** : OK

**Résultat clé** : Moteur à courant continu : θ GP 0.027 ± 0.001 / PID-DE 0.017 ± 0.001 ; Procédé instable (a = 0,8) : θ GP 0.009 ± 0.001 / PID-DE 0.009 ± 0.000 ; Réservoir (non linéaire) : θ GP 0.018 ± 0.002 / PID-DE 0.011 ± 0.000

Moyenne ± IC95 sur 30 graines par méthode et par procédé (référence 1, 10 s, pas 0,05 s, coût quadratique ℧ = 0,01).

| Procédé | Méthode | θ | IAE | Dépassement (%) | Erreur finale | Énergie | Chatter (bruit 0.05) | Divergences |
|---|---|---|---|---|---|---|---|---|
| Moteur à courant continu | GP | 0.0274 ± 0.0010 | 0.62 ± 0.07 | 25.41 ± 4.98 | 0.0272 ± 0.0074 | 4.87 ± 0.09 | 1.42 ± 0.41 | 0 |
| Moteur à courant continu | PID-DE | 0.0172 ± 0.0009 | 0.18 ± 0.03 | 10.94 ± 2.64 | 0.0000 ± 0.0000 | 6.26 ± 0.10 | 18.34 ± 0.93 | 0 |
| Procédé instable (a = 0,8) | GP | 0.0092 ± 0.0005 | 0.27 ± 0.05 | 0.86 ± 0.63 | 0.0216 ± 0.0042 | 6.79 ± 0.36 | 25.42 ± 10.32 | 0 |
| Procédé instable (a = 0,8) | PID-DE | 0.0092 ± 0.0000 | 0.14 ± 0.00 | 11.02 ± 0.05 | 0.0000 ± 0.0000 | 8.03 ± 0.01 | 29.21 ± 1.05 | 0 |
| Réservoir (non linéaire) | GP | 0.0178 ± 0.0018 | 0.62 ± 0.12 | 0.89 ± 0.72 | 0.0475 ± 0.0131 | 6.48 ± 0.71 | 13.16 ± 8.82 | 0 |
| Réservoir (non linéaire) | PID-DE | 0.0108 ± 0.0000 | 0.08 ± 0.00 | 0.07 ± 0.13 | 0.0000 ± 0.0000 | 7.85 ± 0.02 | 11.40 ± 0.07 | 0 |

## Graphiques

![autres_procedes.png](GP-09/autres_procedes.png)

## GP-10 — Panne de CVM pendant l'exploitation de la loi

- **Domaine / cas** : Article — GP (génération des lois) / pannes
- **But** : Mesurer ce que devient le plant quand la CVM qui applique la loi tombe (le checkpoint protège le calcul, pas la commande) : transitoire ou régime établi, actionneur qui maintient σ ou passe à σ = 0.
- **Mesures** : dérive pendant la panne, temps de récupération, IAE après la panne, divergences
- **Origine** : nouveau
- **Profil** : complet · durée 5.8 s · 2026-12-12T07:29:33
- **Verdict** : OK

**Résultat clé** : panne de 5 s en régime établi (maintien) : dérive GP 0.178 ± 0.061, PID-DE 0.005 ± 0.001

| Loi | Phase | Mode | Durée (s) | failure_drift | recovery_time | iae_after |
|---|---|---|---|---|---|---|
| GP | transitoire | hold | 0.5 | 0.366 ± 0.053 | 18.525 ± 3.208 | 2.834 ± 0.692 |
| GP | transitoire | hold | 1.0 | 0.406 ± 0.058 | 17.743 ± 3.172 | 4.399 ± 3.326 |
| GP | transitoire | hold | 2.0 | 0.703 ± 0.127 | 17.672 ± 2.824 | 4.126 ± 1.563 |
| GP | transitoire | hold | 5.0 | 1.073 ± 0.116 | 14.978 ± 2.651 | 2.325 ± 0.585 |
| GP | transitoire | zero | 0.5 | 0.353 ± 0.057 | 18.467 ± 3.253 | 2.744 ± 0.705 |
| GP | transitoire | zero | 1.0 | 0.399 ± 0.051 | 18.407 ± 3.001 | 4.367 ± 2.539 |
| GP | transitoire | zero | 2.0 | 1.360 ± 0.052 | 18.507 ± 2.523 | 18.384 ± 19.239 |
| GP | transitoire | zero | 5.0 | 1.692 ± 0.069 | 15.128 ± 2.507 | 2.571 ± 0.572 |
| GP | régime établi | hold | 0.5 | 0.125 ± 0.034 | 11.117 ± 2.232 | 1.735 ± 0.457 |
| GP | régime établi | hold | 1.0 | 0.139 ± 0.038 | 10.663 ± 2.143 | 1.646 ± 0.432 |
| GP | régime établi | hold | 2.0 | 0.169 ± 0.057 | 9.967 ± 2.001 | 1.656 ± 0.421 |
| GP | régime établi | hold | 5.0 | 0.178 ± 0.061 | 7.635 ± 1.534 | 1.152 ± 0.309 |
| GP | régime établi | zero | 0.5 | 0.294 ± 0.029 | 11.827 ± 1.732 | 3.517 ± 1.932 |
| GP | régime établi | zero | 1.0 | 0.777 ± 0.024 | 11.858 ± 1.464 | 6.711 ± 3.414 |
| GP | régime établi | zero | 2.0 | 1.660 ± 0.025 | 11.622 ± 1.089 | 10.764 ± 10.068 |
| GP | régime établi | zero | 5.0 | 1.710 ± 0.024 | 8.468 ± 1.057 | 1.790 ± 0.312 |
| PID-DE | transitoire | hold | 0.5 | 0.099 ± 0.003 | 0.902 ± 0.016 | 0.200 ± 0.013 |
| PID-DE | transitoire | hold | 1.0 | 0.528 ± 0.007 | 2.050 ± 0.050 | 0.559 ± 0.015 |
| PID-DE | transitoire | hold | 2.0 | 1.497 ± 0.016 | 7.538 ± 0.043 | 2.110 ± 0.030 |
| PID-DE | transitoire | hold | 5.0 | 1.603 ± 0.016 | 10.287 ± 0.139 | 4.015 ± 0.046 |
| PID-DE | transitoire | zero | 0.5 | 0.122 ± 0.004 | 0.883 ± 0.013 | 0.197 ± 0.012 |
| PID-DE | transitoire | zero | 1.0 | 0.611 ± 0.005 | 2.403 ± 0.084 | 0.671 ± 0.008 |
| PID-DE | transitoire | zero | 2.0 | 1.687 ± 0.004 | 7.980 ± 0.095 | 2.415 ± 0.010 |
| PID-DE | transitoire | zero | 5.0 | 1.797 ± 0.003 | 10.668 ± 0.183 | 4.542 ± 0.013 |
| PID-DE | régime établi | hold | 0.5 | 0.004 ± 0.001 | 0.000 ± 0.000 | 0.012 ± 0.002 |
| PID-DE | régime établi | hold | 1.0 | 0.004 ± 0.001 | 0.000 ± 0.000 | 0.010 ± 0.002 |
| PID-DE | régime établi | hold | 2.0 | 0.004 ± 0.001 | 0.000 ± 0.000 | 0.006 ± 0.002 |
| PID-DE | régime établi | hold | 5.0 | 0.005 ± 0.001 | 0.000 ± 0.000 | 0.010 ± 0.000 |
| PID-DE | régime établi | zero | 0.5 | 0.214 ± 0.000 | 1.837 ± 0.031 | 0.339 ± 0.003 |
| PID-DE | régime établi | zero | 1.0 | 0.764 ± 0.000 | 4.897 ± 0.021 | 1.018 ± 0.005 |
| PID-DE | régime établi | zero | 2.0 | 1.748 ± 0.000 | 8.592 ± 0.130 | 2.764 ± 0.008 |
| PID-DE | régime établi | zero | 5.0 | 1.797 ± 0.000 | 10.000 ± 0.000 | 4.649 ± 0.022 |
| PID article | transitoire | hold | 0.5 | 0.092 ± 0.000 | 1.050 ± 0.000 | 0.286 ± 0.000 |
| PID article | transitoire | hold | 1.0 | 0.686 ± 0.000 | 2.000 ± 0.000 | 0.807 ± 0.000 |
| PID article | transitoire | hold | 2.0 | 2.085 ± 0.000 | 7.900 ± 0.000 | 2.927 ± 0.000 |
| PID article | transitoire | hold | 5.0 | 2.232 ± 0.000 | 10.700 ± 0.000 | 5.395 ± 0.000 |
| PID article | transitoire | zero | 0.5 | 0.095 ± 0.000 | 1.200 ± 0.000 | 0.287 ± 0.000 |
| PID article | transitoire | zero | 1.0 | 0.534 ± 0.000 | 1.900 ± 0.000 | 0.605 ± 0.000 |
| PID article | transitoire | zero | 2.0 | 1.736 ± 0.000 | 7.200 ± 0.000 | 2.365 ± 0.000 |
| PID article | transitoire | zero | 5.0 | 1.876 ± 0.000 | 10.100 ± 0.000 | 4.425 ± 0.000 |
| PID article | régime établi | hold | 0.5 | 0.005 ± 0.000 | 0.000 ± 0.000 | 0.012 ± 0.000 |
| PID article | régime établi | hold | 1.0 | 0.005 ± 0.000 | 0.000 ± 0.000 | 0.010 ± 0.000 |
| PID article | régime établi | hold | 2.0 | 0.005 ± 0.000 | 0.000 ± 0.000 | 0.006 ± 0.000 |
| PID article | régime établi | hold | 5.0 | 0.006 ± 0.000 | 0.000 ± 0.000 | 0.013 ± 0.000 |
| PID article | régime établi | zero | 0.5 | 0.214 ± 0.000 | 1.900 ± 0.000 | 0.379 ± 0.000 |
| PID article | régime établi | zero | 1.0 | 0.764 ± 0.000 | 4.350 ± 0.000 | 1.069 ± 0.000 |
| PID article | régime établi | zero | 2.0 | 1.747 ± 0.000 | 8.050 ± 0.000 | 2.793 ± 0.000 |
| PID article | régime établi | zero | 5.0 | 1.796 ± 0.000 | 10.000 ± 0.000 | 4.697 ± 0.000 |
| PID-DE article | transitoire | hold | 0.5 | 0.096 ± 0.000 | 0.900 ± 0.000 | 0.194 ± 0.000 |
| PID-DE article | transitoire | hold | 1.0 | 0.525 ± 0.000 | 2.100 ± 0.000 | 0.565 ± 0.000 |
| PID-DE article | transitoire | hold | 2.0 | 1.500 ± 0.000 | 7.500 ± 0.000 | 2.120 ± 0.000 |
| PID-DE article | transitoire | hold | 5.0 | 1.609 ± 0.000 | 10.200 ± 0.000 | 4.033 ± 0.000 |
| PID-DE article | transitoire | zero | 0.5 | 0.119 ± 0.000 | 0.900 ± 0.000 | 0.190 ± 0.000 |
| PID-DE article | transitoire | zero | 1.0 | 0.606 ± 0.000 | 2.400 ± 0.000 | 0.673 ± 0.000 |
| PID-DE article | transitoire | zero | 2.0 | 1.685 ± 0.000 | 7.900 ± 0.000 | 2.418 ± 0.000 |
| PID-DE article | transitoire | zero | 5.0 | 1.797 ± 0.000 | 10.550 ± 0.000 | 4.546 ± 0.000 |
| PID-DE article | régime établi | hold | 0.5 | 0.004 ± 0.000 | 0.000 ± 0.000 | 0.010 ± 0.000 |
| PID-DE article | régime établi | hold | 1.0 | 0.004 ± 0.000 | 0.000 ± 0.000 | 0.009 ± 0.000 |
| PID-DE article | régime établi | hold | 2.0 | 0.004 ± 0.000 | 0.000 ± 0.000 | 0.005 ± 0.000 |
| PID-DE article | régime établi | hold | 5.0 | 0.005 ± 0.000 | 0.000 ± 0.000 | 0.010 ± 0.000 |
| PID-DE article | régime établi | zero | 0.5 | 0.214 ± 0.000 | 1.850 ± 0.000 | 0.341 ± 0.000 |
| PID-DE article | régime établi | zero | 1.0 | 0.764 ± 0.000 | 4.900 ± 0.000 | 1.023 ± 0.000 |
| PID-DE article | régime établi | zero | 2.0 | 1.748 ± 0.000 | 8.500 ± 0.000 | 2.771 ± 0.000 |
| PID-DE article | régime établi | zero | 5.0 | 1.797 ± 0.000 | 10.000 ± 0.000 | 4.662 ± 0.000 |
| GP article (21) | transitoire | hold | 0.5 | 0.191 ± 0.000 | 2.750 ± 0.000 | 1.190 ± 0.000 |
| GP article (21) | transitoire | hold | 1.0 | 0.191 ± 0.000 | 2.300 ± 0.000 | 1.128 ± 0.000 |
| GP article (21) | transitoire | hold | 2.0 | 0.261 ± 0.000 | 4.150 ± 0.000 | 1.265 ± 0.000 |
| GP article (21) | transitoire | hold | 5.0 | 0.712 ± 0.000 | 2.800 ± 0.000 | 0.854 ± 0.000 |
| GP article (21) | transitoire | zero | 0.5 | 0.191 ± 0.000 | 1.300 ± 0.000 | 1.144 ± 0.000 |
| GP article (21) | transitoire | zero | 1.0 | 0.354 ± 0.000 | 4.750 ± 0.000 | 1.729 ± 0.000 |
| GP article (21) | transitoire | zero | 2.0 | 1.450 ± 0.000 | 22.000 ± 0.000 | 26.787 ± 0.000 |
| GP article (21) | transitoire | zero | 5.0 | 1.749 ± 0.000 | 4.050 ± 0.000 | 1.133 ± 0.000 |
| GP article (21) | régime établi | hold | 0.5 | 0.047 ± 0.000 | 0.000 ± 0.000 | 0.679 ± 0.000 |
| GP article (21) | régime établi | hold | 1.0 | 0.047 ± 0.000 | 0.000 ± 0.000 | 0.656 ± 0.000 |
| GP article (21) | régime établi | hold | 2.0 | 0.047 ± 0.000 | 0.000 ± 0.000 | 0.609 ± 0.000 |
| GP article (21) | régime établi | hold | 5.0 | 0.047 ± 0.000 | 0.000 ± 0.000 | 0.468 ± 0.000 |
| GP article (21) | régime établi | zero | 0.5 | 0.248 ± 0.000 | 4.300 ± 0.000 | 1.013 ± 0.000 |
| GP article (21) | régime établi | zero | 1.0 | 0.775 ± 0.000 | 7.250 ± 0.000 | 2.604 ± 0.000 |
| GP article (21) | régime établi | zero | 2.0 | 1.716 ± 0.000 | 13.000 ± 0.000 | 15.561 ± 0.000 |
| GP article (21) | régime établi | zero | 5.0 | 1.763 ± 0.000 | 4.800 ± 0.000 | 1.193 ± 0.000 |

## Graphiques

![indicateurs_panne_hold.png](GP-10/indicateurs_panne_hold.png)
![indicateurs_panne_zero.png](GP-10/indicateurs_panne_zero.png)
![trajectoires_panne.png](GP-10/trajectoires_panne.png)

## CK-01 — Coût du checkpointing sans panne

- **Domaine / cas** : Article — checkpointing (tâche générique) / normal
- **But** : Chiffrer le prix des sauvegardes quand aucune panne ne survient, selon l'intervalle et le coût de sauvegarde φc.
- **Mesures** : temps total, nombre de checkpoints, surcoût (%)
- **Origine** : nouveau
- **Profil** : complet · durée 0.0 s · 2026-12-12T07:29:39
- **Verdict** : OK

**Résultat clé** : sans panne, φc = 0,5 et I = 5 s coûtent 8.3 % ; pire cas 400 % (φc = 5.0, I = 1.0 s)

| φc (s) | I (s) | Checkpoints | Temps (s) | Surcoût (%) |
|---|---|---|---|---|
| 0.1 | 1.0 | 29 | 32.9 | 9.7 |
| 0.1 | 2.0 | 14 | 31.4 | 4.7 |
| 0.1 | 5.0 | 5 | 30.5 | 1.7 |
| 0.1 | 10.0 | 2 | 30.2 | 0.7 |
| 0.1 | 15.0 | 1 | 30.1 | 0.3 |
| 0.5 | 1.0 | 29 | 44.5 | 48.3 |
| 0.5 | 2.0 | 14 | 37.0 | 23.3 |
| 0.5 | 5.0 | 5 | 32.5 | 8.3 |
| 0.5 | 10.0 | 2 | 31.0 | 3.3 |
| 0.5 | 15.0 | 1 | 30.5 | 1.7 |
| 1.0 | 1.0 | 28 | 58.0 | 93.3 |
| 1.0 | 2.0 | 14 | 44.0 | 46.7 |
| 1.0 | 5.0 | 5 | 35.0 | 16.7 |
| 1.0 | 10.0 | 2 | 32.0 | 6.7 |
| 1.0 | 15.0 | 1 | 31.0 | 3.3 |
| 2.0 | 1.0 | 27 | 84.0 | 180.0 |
| 2.0 | 2.0 | 13 | 56.0 | 86.7 |
| 2.0 | 5.0 | 5 | 40.0 | 33.3 |
| 2.0 | 10.0 | 2 | 34.0 | 13.3 |
| 2.0 | 15.0 | 1 | 32.0 | 6.7 |
| 5.0 | 1.0 | 24 | 150.0 | 400.0 |
| 5.0 | 2.0 | 12 | 90.0 | 200.0 |
| 5.0 | 5.0 | 4 | 50.0 | 66.7 |
| 5.0 | 10.0 | 2 | 40.0 | 33.3 |
| 5.0 | 15.0 | 1 | 35.0 | 16.7 |

## Graphiques

![surcout_sans_panne.png](CK-01/surcout_sans_panne.png)

## CK-02 — Configuration de référence et intervalle optimal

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

![temps_selon_intervalle.png](CK-02/temps_selon_intervalle.png)
![decomposition.png](CK-02/decomposition.png)

## CK-03 — Sensibilité au taux de panne η

- **Domaine / cas** : Article — checkpointing (tâche générique) / pannes
- **But** : Situer à partir de quelle fréquence de pannes le checkpoint devient utile (η de 0 à 0,2 s⁻¹).
- **Mesures** : temps moyen, gain, H(K*)
- **Origine** : article (Table 8), étendu
- **Profil** : complet · durée 13.6 s · 2026-12-12T07:30:03
- **Verdict** : OK

**Résultat clé** : gain Young : 6.3 % à η = 0,01 ; 44.1 % à 0,05 ; 96.8 % à 0,2

| η (s⁻¹) | Stratégie | Temps ± IC95 (s) | Gain (%) | H(K*) (s) | Choix du modèle | Restaurations échouées | Sauvegardes interrompues |
|---|---|---|---|---|---|---|---|
| 0 | aucun | 30.00 ± 0.00 | — | 30.5 | sans checkpoint | 0 | 0 |
| 0 | young | 30.00 ± 0.00 | 0.0 ± 0.0 | 30.5 | sans checkpoint | 0 | 0 |
| 0 | K* | 30.00 ± 0.00 | 0.0 ± 0.0 | 30.5 | sans checkpoint | 0 | 0 |
| 0.005 | aucun | 32.80 ± 0.49 | — | 32.3 | K=2 | 0 | 0 |
| 0.005 | young | 32.65 ± 0.29 | 0.4 ± 0.9 | 32.3 | K=2 | 0.009 | 0.007 |
| 0.005 | K* | 32.20 ± 0.30 | 1.8 ± 0.9 | 32.3 | K=2 | 0.007 | 0.004 |
| 0.01 | aucun | 35.63 ± 0.70 | — | 33.4 | K=3 | 0 | 0 |
| 0.01 | young | 33.40 ± 0.34 | 6.3 ± 1.6 | 33.4 | K=3 | 0.024 | 0.007 |
| 0.01 | K* | 33.40 ± 0.34 | 6.3 ± 1.6 | 33.4 | K=3 | 0.024 | 0.007 |
| 0.02 | aucun | 42.09 ± 1.18 | — | 35.2 | K=4 | 0 | 0 |
| 0.02 | young | 35.69 ± 0.43 | 15.2 ± 2.5 | 35.2 | K=4 | 0.054 | 0.037 |
| 0.02 | K* | 35.69 ± 0.43 | 15.2 ± 2.5 | 35.2 | K=4 | 0.054 | 0.037 |
| 0.05 | aucun | 75.82 ± 3.23 | — | 39.1 | K=7 | 0 | 0 |
| 0.05 | young | 42.37 ± 0.78 | 44.1 ± 4.3 | 39.1 | K=7 | 0.165 | 0.159 |
| 0.05 | K* | 42.37 ± 0.78 | 44.1 ± 4.3 | 39.1 | K=7 | 0.165 | 0.159 |
| 0.1 | aucun | 222.40 ± 12.34 | — | 44.6 | K=11 | 0 | 0 |
| 0.1 | young | 54.45 ± 1.41 | 75.5 ± 5.6 | 44.6 | K=11 | 0.424 | 0.514 |
| 0.1 | K* | 53.53 ± 1.34 | 75.9 ± 5.6 | 44.6 | K=11 | 0.418 | 0.57 |
| 0.2 | aucun | 2820.46 ± 174.12 | — | 55 | K=16 | 0 | 0 |
| 0.2 | young | 89.82 ± 3.31 | 96.8 ± 6.2 | 55 | K=16 | 1.35 | 1.94 |
| 0.2 | K* | 87.47 ± 3.24 | 96.9 ± 6.2 | 55 | K=16 | 1.34 | 2.31 |

## Graphiques

![balayage.png](CK-03/balayage.png)

## CK-04 — Sensibilité au coût de sauvegarde φc

- **Domaine / cas** : Article — checkpointing (tâche générique) / pannes
- **But** : Trouver le coût de sauvegarde au-delà duquel le checkpoint est perdant et vérifier que le modèle, avec l'option « sans checkpoint », le détecte.
- **Mesures** : temps moyen, gain, stratégie conseillée par le modèle
- **Origine** : article (Tables 9 et 11)
- **Profil** : complet · durée 6.1 s · 2026-12-12T07:30:10
- **Verdict** : OK

**Résultat clé** : le modèle avec option K = 0 conseille « sans checkpoint » pour 4 configurations ; K* perdant non détecté : 0

| η | φc (s) | Stratégie | Temps ± IC95 (s) | Gain (%) | H(K*) | H sans ckpt | Choix du modèle |
|---|---|---|---|---|---|---|---|
| 0.01 | 0.1 | aucun | 35.63 ± 0.70 | — | 31.6 | 35.7 | K=7 |
| 0.01 | 0.1 | young | 32.19 ± 0.27 | 9.7 ± 1.8 | 31.6 | 35.7 | K=7 |
| 0.01 | 0.1 | K* | 32.19 ± 0.27 | 9.7 ± 1.8 | 31.6 | 35.7 | K=7 |
| 0.01 | 0.5 | aucun | 35.63 ± 0.70 | — | 33.4 | 35.7 | K=3 |
| 0.01 | 0.5 | young | 33.40 ± 0.34 | 6.3 ± 1.6 | 33.4 | 35.7 | K=3 |
| 0.01 | 0.5 | K* | 33.40 ± 0.34 | 6.3 ± 1.6 | 33.4 | 35.7 | K=3 |
| 0.01 | 1 | aucun | 35.63 ± 0.70 | — | 34.9 | 35.7 | K=2 |
| 0.01 | 1 | young | 34.26 ± 0.42 | 3.9 ± 1.4 | 34.9 | 35.7 | K=2 |
| 0.01 | 1 | K* | 34.33 ± 0.42 | 3.6 ± 1.4 | 34.9 | 35.7 | K=2 |
| 0.01 | 2 | aucun | 35.63 ± 0.70 | — | 37.3 | 35.7 | sans checkpoint |
| 0.01 | 2 | young | 36.08 ± 0.53 | -1.2 ± 1.3 | 37.3 | 35.7 | sans checkpoint |
| 0.01 | 2 | K* | 35.50 ± 0.43 | 0.4 ± 1.4 | 37.3 | 35.7 | sans checkpoint |
| 0.01 | 5 | aucun | 35.63 ± 0.70 | — | 42.2 | 35.7 | sans checkpoint |
| 0.01 | 5 | young | 35.63 ± 0.70 | 0.0 ± 0.0 | 42.2 | 35.7 | sans checkpoint |
| 0.01 | 5 | K* | 35.63 ± 0.70 | 0.0 ± 0.0 | 42.2 | 35.7 | sans checkpoint |
| 0.01 | 10 | aucun | 35.63 ± 0.70 | — | 49.5 | 35.7 | sans checkpoint |
| 0.01 | 10 | young | 35.63 ± 0.70 | 0.0 ± 0.0 | 49.5 | 35.7 | sans checkpoint |
| 0.01 | 10 | K* | 35.63 ± 0.70 | 0.0 ± 0.0 | 49.5 | 35.7 | sans checkpoint |
| 0.05 | 0.1 | aucun | 75.82 ± 3.23 | — | 34.3 | 76.6 | K=16 |
| 0.05 | 0.1 | young | 37.28 ± 0.64 | 50.8 ± 4.4 | 34.3 | 76.6 | K=16 |
| 0.05 | 0.1 | K* | 37.28 ± 0.64 | 50.8 ± 4.4 | 34.3 | 76.6 | K=16 |
| 0.05 | 0.5 | aucun | 75.82 ± 3.23 | — | 39.1 | 76.6 | K=7 |
| 0.05 | 0.5 | young | 42.37 ± 0.78 | 44.1 ± 4.3 | 39.1 | 76.6 | K=7 |
| 0.05 | 0.5 | K* | 42.37 ± 0.78 | 44.1 ± 4.3 | 39.1 | 76.6 | K=7 |
| 0.05 | 1 | aucun | 75.82 ± 3.23 | — | 43.3 | 76.6 | K=5 |
| 0.05 | 1 | young | 46.33 ± 0.92 | 38.9 ± 4.2 | 43.3 | 76.6 | K=5 |
| 0.05 | 1 | K* | 46.06 ± 0.91 | 39.2 ± 4.2 | 43.3 | 76.6 | K=5 |
| 0.05 | 2 | aucun | 75.82 ± 3.23 | — | 50.2 | 76.6 | K=4 |
| 0.05 | 2 | young | 54.62 ± 1.32 | 28.0 ± 4.2 | 50.2 | 76.6 | K=4 |
| 0.05 | 2 | K* | 51.57 ± 1.10 | 32.0 ± 4.2 | 50.2 | 76.6 | K=4 |
| 0.05 | 5 | aucun | 75.82 ± 3.23 | — | 69.2 | 76.6 | K=3 |
| 0.05 | 5 | young | 65.29 ± 2.01 | 13.9 ± 4.0 | 69.2 | 76.6 | K=3 |
| 0.05 | 5 | K* | 66.38 ± 1.69 | 12.5 ± 4.0 | 69.2 | 76.6 | K=3 |
| 0.05 | 10 | aucun | 75.82 ± 3.23 | — | 103 | 76.6 | sans checkpoint |
| 0.05 | 10 | young | 75.82 ± 3.23 | 0.0 ± 0.0 | 103 | 76.6 | sans checkpoint |
| 0.05 | 10 | K* | 84.11 ± 2.92 | -10.9 ± 3.5 | 103 | 76.6 | sans checkpoint |

## Graphiques

![balayage.png](CK-04/balayage.png)

## CK-05 — Restaurations échouées (p)

- **Domaine / cas** : Article — checkpointing (tâche générique) / pannes
- **But** : Mesurer l'effet d'un checkpoint corrompu ou d'une SVM indisponible : à partir de quelle fiabilité de restauration le checkpoint est rentable.
- **Mesures** : temps moyen, restaurations échouées, redémarrages, écart au modèle
- **Origine** : article (Table 10), étendu
- **Profil** : complet · durée 5.3 s · 2026-12-12T07:30:17
- **Verdict** : OK

**Résultat clé** : gain φ/K* : -19.1 % à p = 0 ; 20.6 % à p = 0,5 ; 48.8 % à p = 1 ; écart modèle à p = 0 : -48.7 s

| p (restauration réussie) | Stratégie | Temps ± IC95 (s) | Gain (%) | H(K*) (s) | Choix du modèle | Restaurations échouées | Sauvegardes interrompues |
|---|---|---|---|---|---|---|---|
| 0 | aucun | 75.82 ± 3.23 | — | 41.6 | K=7 | 0 | 0 |
| 0 | young | 90.30 ± 4.18 | -19.1 ± 4.9 | 41.6 | K=7 | 2.93 | 0.351 |
| 0 | K* | 90.30 ± 4.18 | -19.1 ± 4.9 | 41.6 | K=7 | 2.93 | 0.351 |
| 0.25 | aucun | 75.82 ± 3.23 | — | 40.9 | K=7 | 0 | 0 |
| 0.25 | young | 73.70 ± 2.99 | 2.8 ± 4.4 | 40.9 | K=7 | 1.91 | 0.274 |
| 0.25 | K* | 73.70 ± 2.99 | 2.8 ± 4.4 | 40.9 | K=7 | 1.91 | 0.274 |
| 0.5 | aucun | 75.82 ± 3.23 | — | 40.2 | K=7 | 0 | 0 |
| 0.5 | young | 60.21 ± 2.18 | 20.6 ± 4.3 | 40.2 | K=7 | 1.12 | 0.24 |
| 0.5 | K* | 60.21 ± 2.18 | 20.6 ± 4.3 | 40.2 | K=7 | 1.12 | 0.24 |
| 0.75 | aucun | 75.82 ± 3.23 | — | 39.5 | K=7 | 0 | 0 |
| 0.75 | young | 48.08 ± 1.24 | 36.6 ± 4.5 | 39.5 | K=7 | 0.468 | 0.188 |
| 0.75 | K* | 48.08 ± 1.24 | 36.6 ± 4.5 | 39.5 | K=7 | 0.468 | 0.188 |
| 0.9 | aucun | 75.82 ± 3.23 | — | 39.1 | K=7 | 0 | 0 |
| 0.9 | young | 42.37 ± 0.78 | 44.1 ± 4.3 | 39.1 | K=7 | 0.165 | 0.159 |
| 0.9 | K* | 42.37 ± 0.78 | 44.1 ± 4.3 | 39.1 | K=7 | 0.165 | 0.159 |
| 1 | aucun | 75.82 ± 3.23 | — | 38.8 | K=7 | 0 | 0 |
| 1 | young | 38.79 ± 0.32 | 48.8 ± 4.1 | 38.8 | K=7 | 0 | 0.144 |
| 1 | K* | 38.79 ± 0.32 | 48.8 ± 4.1 | 38.8 | K=7 | 0 | 0.144 |

## Graphiques

![balayage.png](CK-05/balayage.png)

## CK-06 — Coûts de reprise ε et δ

- **Domaine / cas** : Article — checkpointing (tâche générique) / pannes
- **But** : Vérifier que le gain ne dépend pas d'un choix arbitraire des durées de rollback ε et de redémarrage δ.
- **Mesures** : temps moyen avec et sans checkpoint, gain
- **Origine** : nouveau
- **Profil** : complet · durée 5.2 s · 2026-12-12T07:30:24
- **Verdict** : OK

**Résultat clé** : gain Young entre 35.0 et 54.8 % selon ε et δ

| ε (s) | δ (s) | Stratégie | Temps ± IC95 (s) | Gain (%) |
|---|---|---|---|---|
| 0.1 | 2 | aucun | 75.82 ± 3.23 | — |
| 0.1 | 2 | young | 41.76 ± 0.76 | 44.9 ± 4.3 |
| 0.5 | 2 | aucun | 75.82 ± 3.23 | — |
| 0.5 | 2 | young | 42.37 ± 0.78 | 44.1 ± 4.3 |
| 1 | 2 | aucun | 75.82 ± 3.23 | — |
| 1 | 2 | young | 43.14 ± 0.81 | 43.1 ± 4.3 |
| 2 | 2 | aucun | 75.82 ± 3.23 | — |
| 2 | 2 | young | 44.69 ± 0.87 | 41.1 ± 4.2 |
| 5 | 2 | aucun | 75.82 ± 3.23 | — |
| 5 | 2 | young | 49.32 ± 1.06 | 35.0 ± 4.2 |
| 0.5 | 0.5 | aucun | 70.69 ± 2.90 | — |
| 0.5 | 0.5 | young | 41.58 ± 0.73 | 41.2 ± 4.1 |
| 0.5 | 1 | aucun | 72.40 ± 3.01 | — |
| 0.5 | 1 | young | 41.85 ± 0.74 | 42.2 ± 4.2 |
| 0.5 | 5 | aucun | 86.07 ± 3.90 | — |
| 0.5 | 5 | young | 43.95 ± 0.91 | 48.9 ± 4.6 |
| 0.5 | 10 | aucun | 103.15 ± 5.03 | — |
| 0.5 | 10 | young | 46.59 ± 1.14 | 54.8 ± 4.9 |

## Graphiques

![couts_de_reprise.png](CK-06/couts_de_reprise.png)

## CK-07 — Pannes pendant la sauvegarde

- **Domaine / cas** : Article — checkpointing (tâche générique) / pannes
- **But** : Mesurer la part des sauvegardes perdues quand la CVM tombe pendant l'écriture du checkpoint.
- **Mesures** : sauvegardes interrompues par run, part des sauvegardes perdues, temps moyen
- **Origine** : nouveau
- **Profil** : complet · durée 6.4 s · 2026-12-12T07:30:31
- **Verdict** : OK

**Résultat clé** : jusqu'à 62 % des sauvegardes perdues (η = 0.1, φc = 10.0 s)

| η | φc (s) | Temps ± IC95 (s) | Gain (%) | Sauvegardes réussies | Sauvegardes interrompues | Part perdue (%) |
|---|---|---|---|---|---|---|
| 0.02 | 0.5 | 35.69 ± 0.43 | 15.2 ± 2.5 | 3.1 | 0.037 | 1.18 |
| 0.02 | 1 | 37.20 ± 0.51 | 11.6 ± 2.5 | 2.07 | 0.047 | 2.22 |
| 0.02 | 2 | 39.73 ± 0.76 | 5.6 ± 2.2 | 1.04 | 0.039 | 3.62 |
| 0.02 | 5 | 46.60 ± 1.08 | -10.7 ± 1.6 | 1.02 | 0.115 | 10.2 |
| 0.02 | 10 | 42.09 ± 1.18 | 0.0 ± 0.0 | 0 | 0 | 0 |
| 0.05 | 0.5 | 42.37 ± 0.78 | 44.1 ± 4.3 | 6.55 | 0.159 | 2.37 |
| 0.05 | 1 | 46.33 ± 0.92 | 38.9 ± 4.2 | 4.35 | 0.217 | 4.75 |
| 0.05 | 2 | 54.62 ± 1.32 | 28.0 ± 4.2 | 3.28 | 0.365 | 10 |
| 0.05 | 5 | 65.29 ± 2.01 | 13.9 ± 4.0 | 1.11 | 0.342 | 23.6 |
| 0.05 | 10 | 75.82 ± 3.23 | 0.0 ± 0.0 | 0 | 0 | 0 |
| 0.1 | 0.5 | 54.45 ± 1.41 | 75.5 ± 5.6 | 9.77 | 0.514 | 5 |
| 0.1 | 1 | 64.01 ± 1.90 | 71.2 ± 5.6 | 7.56 | 0.778 | 9.33 |
| 0.1 | 2 | 81.29 ± 2.70 | 63.4 ± 5.6 | 5.17 | 1.17 | 18.4 |
| 0.1 | 5 | 123.81 ± 4.83 | 44.3 ± 5.5 | 2.72 | 1.66 | 37.9 |
| 0.1 | 10 | 208.07 ± 10.03 | 6.4 ± 5.7 | 1.39 | 2.26 | 61.9 |

## Graphiques

![sauvegardes_interrompues.png](CK-07/sauvegardes_interrompues.png)

## CK-08 — Pannes non exponentielles (Weibull)

- **Domaine / cas** : Article — checkpointing (tâche générique) / pannes
- **But** : Vérifier que le checkpoint reste rentable quand les pannes ne suivent pas la loi exponentielle supposée par Young (pannes groupées ou d'usure, même MTBF).
- **Mesures** : temps moyen et gain pour une forme k de 0,5 à 3
- **Origine** : nouveau
- **Profil** : complet · durée 5.9 s · 2026-12-12T07:30:38
- **Verdict** : OK

**Résultat clé** : gain Young selon la forme des pannes (même MTBF de 20 s) : k=0.5 → 31.1 % ; k=1.0 → 44.1 % ; k=3.0 → 82.6 %

Loi de Weibull de même moyenne (MTBF = 1/η = 20 s). k = 1 : exponentielle (hypothèse de Young) ; k < 1 : pannes groupées ; k > 1 : pannes d'usure, plus régulières.

| Forme k | Stratégie | Temps ± IC95 (s) | Gain (%) | Pannes | Travail perdu (s) |
|---|---|---|---|---|---|
| 0.5 | aucun | 66.42 ± 2.60 | — | 4.51 | 27.40 |
| 0.5 | young | 45.76 ± 0.97 | 31.1 ± 3.8 | 3.53 | 8.54 |
| 0.5 | K* | 45.76 ± 0.97 | 31.1 ± 3.8 | 3.53 | 8.54 |
| 0.7 | aucun | 68.59 ± 2.70 | — | 3.65 | 31.29 |
| 0.7 | young | 44.02 ± 0.89 | 35.8 ± 3.9 | 2.68 | 8.11 |
| 0.7 | K* | 44.02 ± 0.89 | 35.8 ± 3.9 | 2.68 | 8.11 |
| 1.0 | aucun | 75.82 ± 3.23 | — | 3.42 | 38.98 |
| 1.0 | young | 42.37 ± 0.78 | 44.1 ± 4.3 | 2.07 | 7.27 |
| 1.0 | K* | 42.37 ± 0.78 | 44.1 ± 4.3 | 2.07 | 7.27 |
| 1.5 | aucun | 90.84 ± 4.12 | — | 3.69 | 53.47 |
| 1.5 | young | 41.21 ± 0.71 | 54.6 ± 4.6 | 1.71 | 6.64 |
| 1.5 | K* | 41.21 ± 0.71 | 54.6 ± 4.6 | 1.71 | 6.64 |
| 2.0 | aucun | 115.60 ± 5.62 | — | 4.64 | 76.32 |
| 2.0 | young | 40.39 ± 0.62 | 65.1 ± 4.9 | 1.55 | 6.05 |
| 2.0 | K* | 40.39 ± 0.62 | 65.1 ± 4.9 | 1.55 | 6.05 |
| 3.0 | aucun | 230.99 ± 13.88 | — | 9.69 | 181.61 |
| 3.0 | young | 40.24 ± 0.63 | 82.6 ± 6.1 | 1.49 | 5.99 |
| 3.0 | K* | 40.24 ± 0.63 | 82.6 ± 6.1 | 1.49 | 5.99 |

## Graphiques

![balayage.png](CK-08/balayage.png)

## CK-09 — Granularité de la tâche

- **Domaine / cas** : Article — checkpointing (tâche générique) / validation
- **But** : Vérifier que le découpage de la tâche en unités (seuls instants où l'on peut sauvegarder) ne fausse pas les résultats.
- **Mesures** : temps moyen Young / φ/K* / sans checkpoint pour 15 à 240 unités
- **Origine** : nouveau
- **Profil** : complet · durée 10.5 s · 2026-12-12T07:30:50
- **Verdict** : OK

**Résultat clé** : temps Young de 42.7 s (15 unités) à 42.4 s (240 unités)

| Unités | Durée d'une unité (s) | Stratégie | Temps ± IC95 (s) | Gain (%) |
|---|---|---|---|---|
| 15 | 2 | aucun | 75.82 ± 3.23 | — |
| 15 | 2 | young | 42.70 ± 0.84 | 43.7 ± 4.3 |
| 15 | 2 | K* | 42.70 ± 0.84 | 43.7 ± 4.3 |
| 30 | 1 | aucun | 75.82 ± 3.23 | — |
| 30 | 1 | young | 42.20 ± 0.77 | 44.3 ± 4.3 |
| 30 | 1 | K* | 42.20 ± 0.77 | 44.3 ± 4.3 |
| 60 | 0.5 | aucun | 75.82 ± 3.23 | — |
| 60 | 0.5 | young | 42.37 ± 0.78 | 44.1 ± 4.3 |
| 60 | 0.5 | K* | 42.37 ± 0.78 | 44.1 ± 4.3 |
| 120 | 0.25 | aucun | 75.82 ± 3.23 | — |
| 120 | 0.25 | young | 42.37 ± 0.78 | 44.1 ± 4.3 |
| 120 | 0.25 | K* | 42.37 ± 0.78 | 44.1 ± 4.3 |
| 240 | 0.125 | aucun | 75.82 ± 3.23 | — |
| 240 | 0.125 | young | 42.37 ± 0.78 | 44.1 ± 4.3 |
| 240 | 0.125 | K* | 42.32 ± 0.77 | 44.2 ± 4.3 |

## Graphiques

![balayage.png](CK-09/balayage.png)

## CK-10 — Validité du modèle analytique H(K)

- **Domaine / cas** : Article — checkpointing (tâche générique) / validation
- **But** : Délimiter le domaine où le modèle analytique prédit correctement le temps de complétion (grille η × p).
- **Mesures** : écart relatif (%) entre H(K*) et la simulation
- **Origine** : article (Table 11), étendu
- **Profil** : complet · durée 7.6 s · 2026-12-12T07:30:58
- **Verdict** : OK

**Résultat clé** : écart ≤ 10 % pour 13/20 configurations ; pire écart -86 % (η = 0.1, p = 0.0)

| η | p | H(K*) (s) | Monte-Carlo ± IC95 (s) | Écart (%) |
|---|---|---|---|---|
| 0.005 | 0 | 32.6 | 33.47 ± 0.52 | -2.73 |
| 0.005 | 0.5 | 32.4 | 32.85 ± 0.43 | -1.26 |
| 0.005 | 0.9 | 32.3 | 32.20 ± 0.30 | 0.437 |
| 0.005 | 1 | 32.3 | 32.08 ± 0.27 | 0.734 |
| 0.01 | 0 | 33.9 | 37.20 ± 0.80 | -8.93 |
| 0.01 | 0.5 | 33.6 | 35.27 ± 0.64 | -4.66 |
| 0.01 | 0.9 | 33.4 | 33.40 ± 0.34 | 0.101 |
| 0.01 | 1 | 33.4 | 32.95 ± 0.24 | 1.31 |
| 0.02 | 0 | 36.1 | 45.49 ± 1.42 | -20.7 |
| 0.02 | 0.5 | 35.6 | 40.07 ± 0.94 | -11.2 |
| 0.02 | 0.9 | 35.2 | 35.69 ± 0.43 | -1.49 |
| 0.02 | 1 | 35 | 34.73 ± 0.29 | 0.924 |
| 0.05 | 0 | 41.6 | 90.30 ± 4.18 | -53.9 |
| 0.05 | 0.5 | 40.2 | 60.21 ± 2.18 | -33.2 |
| 0.05 | 0.9 | 39.1 | 42.37 ± 0.78 | -7.78 |
| 0.05 | 1 | 38.8 | 38.79 ± 0.32 | 0.0153 |
| 0.1 | 0 | 50.3 | 362.56 ± 21.70 | -86.1 |
| 0.1 | 0.5 | 47.1 | 123.88 ± 6.03 | -62 |
| 0.1 | 0.9 | 44.6 | 53.53 ± 1.34 | -16.6 |
| 0.1 | 1 | 44 | 43.94 ± 0.39 | 0.109 |

## Graphiques

![ecart_modele.png](CK-10/ecart_modele.png)

## CK-11 — Carte de rentabilité du checkpoint

- **Domaine / cas** : Article — checkpointing (tâche générique) / analyse
- **But** : Situer la solution pour des pannes réalistes : gain selon le MTBF (20 s à 24 h) et la durée de la tâche (30 s à 24 h).
- **Mesures** : gain (%) selon MTBF, durée de la tâche et φc ; vérification Monte-Carlo
- **Origine** : nouveau
- **Profil** : complet · durée 80.8 s · 2026-12-12T07:32:20
- **Verdict** : OK

**Résultat clé** : avec φc = 0,5 s, le checkpoint fait gagner plus de 5 % dès que η·w ≥ 0.17 (tâche ≥ 0.17 × MTBF) ; pour une tâche de 30 s il faut un MTBF de moins de 180 s

Modèle exact pour des pannes exponentielles et p = 1 (chaque segment est indépendant), sans sauvegarde finale. « — » : tâche impossible à terminer sans checkpoint.

**φc = 0.01 s** — gain (%) du checkpoint (Young, p = 1) par rapport à « sans checkpoint »

| MTBF \ tâche | 30 s | 5 min | 30 min | 1 h | 6 h | 24 h |
|---|---|---|---|---|---|---|
| 20 s | 59 | 100 | 100 | 100 | 100 | 100 |
| 1 min | 23 | 97 | 100 | 100 | 100 | 100 |
| 5 min | 5 | 42 | 99 | 100 | 100 | 100 |
| 30 min | 1 | 8 | 42 | 69 | 100 | 100 |
| 1 h | 0 | 4 | 23 | 42 | 99 | 100 |
| 6 h | 0 | 1 | 4 | 8 | 42 | 93 |
| 24 h | 0 | 0 | 1 | 2 | 12 | 42 |

**φc = 0.5 s** — gain (%) du checkpoint (Young, p = 1) par rapport à « sans checkpoint »

| MTBF \ tâche | 30 s | 5 min | 30 min | 1 h | 6 h | 24 h |
|---|---|---|---|---|---|---|
| 20 s | 50 | 100 | 100 | 100 | 100 | 100 |
| 1 min | 16 | 96 | 100 | 100 | 100 | 100 |
| 5 min | 1 | 39 | 98 | 100 | 100 | 100 |
| 30 min | 0 | 6 | 40 | 68 | 100 | 100 |
| 1 h | 0 | 3 | 22 | 41 | 98 | 100 |
| 6 h | 0 | 0 | 3 | 7 | 41 | 92 |
| 24 h | 0 | -0 | 1 | 2 | 12 | 42 |

**φc = 5.0 s** — gain (%) du checkpoint (Young, p = 1) par rapport à « sans checkpoint »

| MTBF \ tâche | 30 s | 5 min | 30 min | 1 h | 6 h | 24 h |
|---|---|---|---|---|---|---|
| 20 s | 23 | 100 | 100 | 100 | 100 | 100 |
| 1 min | -2 | 95 | 100 | 100 | 100 | 100 |
| 5 min | 0 | 31 | 98 | 100 | 100 | 100 |
| 30 min | 0 | 2 | 37 | 66 | 100 | 100 |
| 1 h | 0 | 0 | 19 | 39 | 98 | 100 |
| 6 h | 0 | 0 | 2 | 6 | 41 | 92 |
| 24 h | 0 | 0 | 0 | 1 | 11 | 41 |

Vérification par Monte-Carlo (φc = 0,5 s) :

| MTBF | Tâche | p | Gain modèle (%) | Gain Monte-Carlo (%) |
|---|---|---|---|---|
| 20 s | 30 s | 1.0 | 50.2 | 50.7 ± 12.5 |
| 20 s | 30 s | 0.9 | 50.2 | 44.2 ± 13.3 |
| 1 min | 5 min | 1.0 | 96.2 | 95.9 ± 20.8 |
| 1 min | 5 min | 0.9 | 96.2 | 94.4 ± 20.9 |
| 5 min | 5 min | 1.0 | 38.7 | 42.2 ± 10.5 |
| 5 min | 5 min | 0.9 | 38.7 | 39.6 ± 10.7 |
| 5 min | 30 min | 1.0 | 98.4 | 98.3 ± 18.2 |
| 5 min | 30 min | 0.9 | 98.4 | 97.6 ± 18.2 |
| 1 h | 1 h | 1.0 | 40.9 | 44.2 ± 10.6 |
| 1 h | 1 h | 0.9 | 40.9 | 41.4 ± 10.7 |
| 1 h | 6 h | 1.0 | 98.5 | 98.4 ± 18.2 |
| 1 h | 6 h | 0.9 | 98.5 | 97.7 ± 18.2 |

## Graphiques

![carte_rentabilite.png](CK-11/carte_rentabilite.png)

## GC-01 — Coût réel de sauvegarde et de restauration de l'état GP

- **Domaine / cas** : Article — GP + checkpointing / mesure
- **But** : Remplacer le φc supposé (0,5 s) par une mesure : taille de l'état GP et temps réels de sauvegarde, de transfert et de restauration sur la machine.
- **Mesures** : taille (Ko), sauvegarde, restauration, transfert (ms), durée d'une génération
- **Origine** : nouveau
- **Profil** : complet · durée 36.3 s · 2026-12-12T07:32:58
- **Verdict** : OK

**Résultat clé** : population 40 : état de 13.7 Ko, sauvegarde 9.69 ms + transfert 100 Mbit/s 1.12 ms → φc réaliste ≈ 10.8 ms (0,5 s dans l'article)

Machine : Windows 11, Python 3.14.7, 12 cœurs. Médiane de 20 sauvegardes par mesure, 3 graines par population ; temps réels, donc propres à cette machine.

| Population | Taille (Ko) | gzip (Ko) | Sauvegarde (ms) | Restauration (ms) | Une génération (ms) | Transfert 100 Mbit/s (ms) | Transfert 1 Gbit/s (ms) |
|---|---|---|---|---|---|---|---|
| 20 | 10.3 ± 0.6 | 4.3 ± 0.1 | 10.90 ± 3.00 | 2.53 ± 0.96 | 78.3 ± 28.3 | 0.84 ± 0.05 | 0.08 ± 0.01 |
| 40 | 13.7 ± 1.4 | 4.7 ± 0.1 | 9.69 ± 1.39 | 2.60 ± 0.31 | 127.6 ± 45.7 | 1.12 ± 0.11 | 0.11 ± 0.01 |
| 100 | 21.1 ± 0.7 | 5.7 ± 0.1 | 11.11 ± 0.56 | 3.60 ± 0.26 | 243.5 ± 97.4 | 1.73 ± 0.06 | 0.17 ± 0.01 |
| 200 | 36.1 ± 0.4 | 7.6 ± 0.0 | 14.82 ± 3.37 | 6.22 ± 0.65 | 320.6 ± 145.3 | 2.95 ± 0.03 | 0.30 ± 0.00 |
| 400 | 65.3 ± 0.9 | 11.0 ± 0.2 | 19.70 ± 1.22 | 10.32 ± 0.93 | 680.6 ± 219.9 | 5.35 ± 0.07 | 0.54 ± 0.01 |

φc réaliste (population 40, disque local + transfert à 100 Mbit/s) : **10.8 ms**.

## Graphiques

![cout_reel_sauvegarde.png](GC-01/cout_reel_sauvegarde.png)

## GC-02 — GP checkpointé sans panne

- **Domaine / cas** : Article — GP + checkpointing / normal
- **But** : Chiffrer le surcoût des sauvegardes sur GP quand rien ne tombe et vérifier que la loi produite est identique à celle obtenue sans checkpoint.
- **Mesures** : temps CVM, checkpoints, surcoût (%), loi identique
- **Origine** : nouveau
- **Profil** : complet · durée 74.1 s · 2026-12-12T07:34:14
- **Verdict** : RÉUSSI

**Résultat clé** : sans panne, une sauvegarde par génération coûte 79.7 ± 0.9 % ; loi identique : oui

| Stratégie | Temps CVM ± IC95 (s) | Checkpoints | Surcoût (%) | Loi identique |
|---|---|---|---|---|
| aucun | 12.08 ± 2.33 | 0.0 ± 0.0 | 0.0 ± 0.0 | 30/30 |
| une sauvegarde par génération | 21.85 ± 4.31 | 19.5 ± 4.0 | 79.7 ± 0.9 | 30/30 |
| toutes les 5 s | 12.96 ± 2.57 | 1.8 ± 0.5 | 6.6 ± 0.9 | 30/30 |

## Graphiques

![surcout_sans_panne.png](GC-02/surcout_sans_panne.png)

## GC-03 — Exactitude de la reprise de GP

- **Domaine / cas** : Article — GP + checkpointing / validation
- **But** : Prouver qu'après rollbacks et redémarrages, sous pannes fréquentes, GP retrouve exactement la loi et le θ de l'exécution sans panne.
- **Mesures** : loi et θ identiques, cohérence du comptage des évaluations (verdict)
- **Origine** : nouveau (abstract de l'article)
- **Profil** : complet · durée 558.8 s · 2026-12-12T07:43:33
- **Verdict** : RÉUSSI

**Résultat clé** : loi identique 180/180, θ identique 180/180, 861 rollbacks et 1796 redémarrages exercés

| Contrôle | Résultat |
|---|---|
| Exécutions (η = 0,2, p ∈ {1 ; 0,5}) | 180 |
| Rollbacks / redémarrages exercés | 861 / 1796 |
| Loi finale identique à la référence sans panne | 180/180 |
| θ final identique | 180/180 |
| total = utiles + recalculées | 180/180 |


## GC-04 — GP sous pannes : configuration de référence

- **Domaine / cas** : Article — GP + checkpointing / pannes
- **But** : Mesurer le bénéfice principal annoncé par l'article : réduction du temps CVM et des évaluations recalculées, sur des runs appariés (sans checkpoint, Young, une sauvegarde par génération).
- **Mesures** : temps CVM, évaluations recalculées, travail perdu, gains appariés, distribution, loi identique
- **Origine** : article (abstract : 56,73 % et 92,34 %)
- **Profil** : complet · durée 780.8 s · 2026-12-12T07:56:34
- **Verdict** : OK

**Résultat clé** : Young : temps 24.8 ± 11.6 %, recalculs 72.9 ± 28.9 % ; par génération : temps -15.8 ± 12.2 % (300 runs)

Temps sans panne : 11.92 ± 0.74 s.

| Stratégie | Temps CVM ± IC95 (s) | Gain temps | Éval. recalculées | Gain recalculs | Plus lent que « aucun » | Loi identique |
|---|---|---|---|---|---|---|
| aucun | 21.20 ± 3.16 | — | 559 ± 175 | — | — | 300/300 |
| young | 15.94 ± 1.19 | 24.8 ± 11.6 % | 152 ± 35 | 72.9 ± 28.9 % | 79 % des runs | 300/300 |
| génération | 24.56 ± 1.82 | -15.8 ± 12.2 % | 91 ± 32 | 83.8 ± 31.2 % | 81 % des runs | 300/300 |

Valeurs annoncées dans l'abstract actuel : 56,73 % (temps) et 92,34 % (recalculs), sur 12 runs.

## Graphiques

![runs_apparies.png](GC-04/runs_apparies.png)
![moyennes.png](GC-04/moyennes.png)

## GC-05 — GP sous pannes : taux de panne et distribution

- **Domaine / cas** : Article — GP + checkpointing / pannes
- **But** : Montrer comment le gain évolue avec η et comment le checkpoint supprime les pires cas (médiane, centiles, pire run).
- **Mesures** : temps CVM, évaluations recalculées, gains, centiles
- **Origine** : nouveau
- **Profil** : complet · durée 5442.9 s · 2026-12-12T09:27:19
- **Verdict** : OK

**Résultat clé** : gain en temps (Young) : η=0.01 → -0.4 ± 1.4 % ; η=0.05 → 24.8 ± 11.6 % ; η=0.2 → 89.1 ± 39.7 %

| η (s⁻¹) | Stratégie | Temps CVM ± IC95 (s) | Gain temps | Éval. recalculées | Gain recalculs | Plus lent que « aucun » | Loi identique |
|---|---|---|---|---|---|---|---|
| 0.01 | aucun | 12.98 ± 0.91 | — | 62 ± 25 | — | — | 300/300 |
| 0.01 | young | 13.04 ± 0.88 | -0.4 ± 1.4 % | 46 ± 19 | 25.6 ± 20.5 % | 44 % des runs | 300/300 |
| 0.02 | aucun | 14.37 ± 1.20 | — | 145 ± 48 | — | — | 300/300 |
| 0.02 | young | 13.90 ± 0.95 | 3.3 ± 3.5 % | 82 ± 23 | 43.5 ± 23.7 % | 58 % des runs | 300/300 |
| 0.05 | aucun | 21.20 ± 3.16 | — | 559 ± 175 | — | — | 300/300 |
| 0.05 | young | 15.94 ± 1.19 | 24.8 ± 11.6 % | 152 ± 35 | 72.9 ± 28.9 % | 79 % des runs | 300/300 |
| 0.1 | aucun | 39.52 ± 8.49 | — | 1587 ± 488 | — | — | 300/300 |
| 0.1 | young | 19.35 ± 1.61 | 51.0 ± 19.4 % | 283 ± 55 | 82.2 ± 29.8 % | 56 % des runs | 300/300 |
| 0.2 | aucun | 246.30 ± 98.96 | — | 12396 ± 5291 | — | — | 300/300 |
| 0.2 | young | 26.91 ± 2.70 | 89.1 ± 39.7 % | 539 ± 105 | 95.6 ± 42.4 % | 33 % des runs | 300/300 |

## Graphiques

![balayage.png](GC-05/balayage.png)

## GC-06 — GP sous pannes : durée de l'optimisation

- **Domaine / cas** : Article — GP + checkpointing / pannes
- **But** : Isoler l'effet de la durée de l'optimisation (arrêt par stagnation désactivé) : à partir de quelle durée relative au MTBF le checkpoint de GP est rentable.
- **Mesures** : gain en temps et en évaluations selon la durée
- **Origine** : nouveau
- **Profil** : complet · durée 6101.6 s · 2026-12-12T11:09:02
- **Verdict** : OK

**Résultat clé** : gain en temps (Young), tâche GP complète : 8 s → 0.2 ± 3.3 % ; 15 s → 19.0 ± 5.9 % ; 30 s → 45.4 ± 7.7 % ; 45 s → 65.5 ± 10.4 %

Arrêt par stagnation désactivé : GP exécute toutes ses générations, la durée de la tâche vaut lg / mips.

| lg (MI) | Stratégie | Temps CVM ± IC95 (s) | Gain temps | Éval. recalculées | Gain recalculs | Plus lent que « aucun » | Loi identique |
|---|---|---|---|---|---|---|---|
| 15000.0 | aucun | 9.63 ± 0.45 | — | 405 ± 93 | — | — | 300/300 |
| 15000.0 | young | 9.61 ± 0.34 | 0.2 ± 3.3 % | 287 ± 64 | 29.2 ± 17.3 % | 92 % des runs | 300/300 |
| 30000.0 | aucun | 24.96 ± 1.64 | — | 1180 ± 201 | — | — | 300/300 |
| 30000.0 | young | 20.21 ± 0.57 | 19.0 ± 5.9 % | 391 ± 65 | 66.8 ± 15.5 % | 64 % des runs | 300/300 |
| 60000.0 | aucun | 77.32 ± 5.90 | — | 3078 ± 389 | — | — | 300/300 |
| 60000.0 | young | 42.24 ± 1.54 | 45.4 ± 7.7 % | 516 ± 94 | 83.2 ± 12.7 % | 36 % des runs | 300/300 |
| 90000.0 | aucun | 189.65 ± 19.41 | — | 6474 ± 874 | — | — | 300/300 |
| 90000.0 | young | 65.50 ± 2.39 | 65.5 ± 10.4 % | 629 ± 100 | 90.3 ± 13.7 % | 26 % des runs | 300/300 |

## Graphiques

![balayage.png](GC-06/balayage.png)

## GC-07 — GP sous pannes : restaurations échouées

- **Domaine / cas** : Article — GP + checkpointing / pannes
- **But** : Mesurer pour GP l'effet d'une restauration non fiable et vérifier la correction de la reprise dans ce cas.
- **Mesures** : temps CVM, restaurations échouées, gains
- **Origine** : nouveau
- **Profil** : complet · durée 1942.5 s · 2026-12-12T11:41:26
- **Verdict** : OK

**Résultat clé** : gain en temps (Young) : p=0.0 → -13.4 ± 12.2 % ; p=0.5 → 9.4 ± 12.8 % ; p=0.9 → 24.8 ± 11.6 % ; p=1.0 → 27.1 ± 11.8 %

| p | Stratégie | Temps CVM ± IC95 (s) | Gain temps | Éval. recalculées | Gain recalculs | Plus lent que « aucun » | Loi identique |
|---|---|---|---|---|---|---|---|
| 0.0 | aucun | 21.20 ± 3.16 | — | 559 ± 175 | — | — | 300/300 |
| 0.0 | young | 24.04 ± 3.78 | -13.4 ± 12.2 % | 632 ± 198 | -13.0 ± 28.5 % | 88 % des runs | 300/300 |
| 0.5 | aucun | 21.20 ± 3.16 | — | 559 ± 175 | — | — | 300/300 |
| 0.5 | young | 19.21 ± 2.49 | 9.4 ± 12.8 % | 342 ± 123 | 38.9 ± 30.8 % | 87 % des runs | 300/300 |
| 0.9 | aucun | 21.20 ± 3.16 | — | 559 ± 175 | — | — | 300/300 |
| 0.9 | young | 15.94 ± 1.19 | 24.8 ± 11.6 % | 152 ± 35 | 72.9 ± 28.9 % | 79 % des runs | 300/300 |
| 1.0 | aucun | 21.20 ± 3.16 | — | 559 ± 175 | — | — | 300/300 |
| 1.0 | young | 15.47 ± 1.05 | 27.1 ± 11.8 % | 122 ± 23 | 78.1 ± 29.2 % | 76 % des runs | 300/300 |

## Graphiques

![balayage.png](GC-07/balayage.png)

## GC-08 — GP sous pannes : coût de sauvegarde

- **Domaine / cas** : Article — GP + checkpointing / pannes
- **But** : Situer le seuil de coût de sauvegarde au-delà duquel checkpointer GP n'est plus rentable.
- **Mesures** : temps CVM, sauvegardes interrompues, gains
- **Origine** : nouveau
- **Profil** : complet · durée 1949.5 s · 2026-12-12T12:13:57
- **Verdict** : OK

**Résultat clé** : gain en temps (Young) : φc=0.1 s → 33.2 ± 12.6 % ; φc=0.5 s → 24.8 ± 11.6 % ; φc=2.0 s → 10.2 ± 10.6 % ; φc=5.0 s → -6.6 ± 10.2 %

| φc (s) | Stratégie | Temps CVM ± IC95 (s) | Gain temps | Éval. recalculées | Gain recalculs | Plus lent que « aucun » | Loi identique |
|---|---|---|---|---|---|---|---|
| 0.1 | aucun | 21.20 ± 3.16 | — | 559 ± 175 | — | — | 300/300 |
| 0.1 | young | 14.15 ± 0.94 | 33.2 ± 12.6 % | 76 ± 21 | 86.4 ± 30.8 % | 71 % des runs | 300/300 |
| 0.5 | aucun | 21.20 ± 3.16 | — | 559 ± 175 | — | — | 300/300 |
| 0.5 | young | 15.94 ± 1.19 | 24.8 ± 11.6 % | 152 ± 35 | 72.9 ± 28.9 % | 79 % des runs | 300/300 |
| 2.0 | aucun | 21.20 ± 3.16 | — | 559 ± 175 | — | — | 300/300 |
| 2.0 | young | 19.03 ± 1.87 | 10.2 ± 10.6 % | 322 ± 77 | 42.4 ± 26.3 % | 42 % des runs | 300/300 |
| 5.0 | aucun | 21.20 ± 3.16 | — | 559 ± 175 | — | — | 300/300 |
| 5.0 | young | 22.61 ± 2.74 | -6.6 ± 10.2 % | 547 ± 128 | 2.2 ± 24.3 % | 23 % des runs | 300/300 |

## Graphiques

![balayage.png](GC-08/balayage.png)

## GC-09 — Checkpoint contre redondance

- **Domaine / cas** : Article — GP + checkpointing / pannes
- **But** : Comparer le checkpoint aux solutions classiques (CVM de secours à chaud, réplication active) en temps et en ressources consommées, faute de travail publié comparable.
- **Mesures** : temps CVM, gain, CVM·s consommées, évaluations recalculées
- **Origine** : nouveau
- **Profil** : complet · durée 1096.0 s · 2026-12-12T12:32:15
- **Verdict** : OK

**Résultat clé** : temps : Young 24.8 ± 11.6 %, secours à chaud 40.4 ± 12.7 %, réplication 30.8 ± 11.4 % ; CVM·s : Young 15.9 contre 25.3 (secours) et 29.3 (réplication)

Secours à chaud : synchronisation de l'état à chaque génération (10 ms), bascule en 0.5 s. Réplication active : deux CVM indépendantes, la première qui termine l'emporte. CVM·s = temps × nombre de CVM mobilisées.

| Stratégie | Ressources | Temps ± IC95 (s) | Gain en temps | CVM·s consommées | Éval. recalculées | Loi identique |
|---|---|---|---|---|---|---|
| aucun | 1 CVM | 21.20 ± 3.16 | — | 21.20 ± 3.16 | 559 ± 175 | 300/300 |
| young | 1 CVM + stockage SVM | 15.94 ± 1.19 | 24.8 ± 11.6 % | 15.94 ± 1.19 | 152 ± 35 | 300/300 |
| secours à chaud | 2 CVM | 12.63 ± 0.77 | 40.4 ± 12.7 % | 25.27 ± 1.55 | 1 ± 1 | 300/300 |
| réplication active | 2 CVM | 14.67 ± 1.54 | 30.8 ± 11.4 % | 29.33 ± 3.07 | 161 ± 74 | 300/300 |

## Graphiques

![checkpoint_contre_redondance.png](GC-09/checkpoint_contre_redondance.png)

## GC-10 — Effet du checkpoint sur la commande en boucle fermée

- **Domaine / cas** : Article — GP + checkpointing / pannes
- **But** : Traduire le gain de calcul en qualité de commande : erreur de suivi supplémentaire due au délai de déploiement de la loi GP (loi de repli jusqu'au déploiement), avec et sans checkpoint.
- **Mesures** : erreur de suivi supplémentaire (IAE), gain apparié, 99ᵉ centile, selon η
- **Origine** : nouveau (section 5.5)
- **Profil** : complet · durée 37.7 s · 2026-12-19T12:51:05
- **Verdict** : OK

**Résultat clé** : η = 0.05 : erreur de suivi supplémentaire due au délai de déploiement 9.85 ± 3.84 sans checkpoint, 7.44 ± 3.13 avec (gain 24.4 ± 12.7 %)

Loi de repli `σ = 2*e` jusqu'au déploiement de la loi GP, puis loi GP. Pour chaque paire de runs, les trois simulations (déploiement immédiat, sans checkpoint, avec checkpoint) couvrent le même horizon max(T) + 20 s ; erreur supplémentaire = IAE avec délai − IAE avec déploiement immédiat. Temps de déploiement = temps CVM mesuré par GC-05 (mêmes runs appariés).

| η (s⁻¹) | Erreur supplémentaire sans checkpoint | Avec checkpoint (Young) | Gain apparié | 99ᵉ centile sans | 99ᵉ centile avec |
|---|---|---|---|---|---|
| 0.01 | 6.55 ± 3.53 | 6.51 ± 3.54 | 0.6 ± 2.3 % | 25.5 | 26.1 |
| 0.02 | 7.21 ± 3.63 | 6.80 ± 3.13 | 5.7 ± 8.0 % | 38.5 | 29.1 |
| 0.05 | 9.85 ± 3.84 | 7.44 ± 3.13 | 24.4 ± 12.7 % | 101.7 | 29.1 |
| 0.1 | 16.06 ± 4.72 | 7.95 ± 1.42 | 50.5 ± 22.9 % | 191.2 | 45.4 |
| 0.2 | 102.49 ± 44.38 | 9.63 ± 1.85 | 90.6 ± 42.8 % | 2269.4 | 60.4 |

## Graphiques

![erreur_suivi_delai.png](GC-10/erreur_suivi_delai.png)

## GC-11 — Ré-optimisation après un changement du procédé

- **Domaine / cas** : Article — GP + checkpointing / pannes
- **But** : Évaluer le scénario complet de l'article : le procédé change, l'ancienne loi se dégrade, GP ré-optimise la loi sur une CVM qui tombe en panne ; mesurer le temps jusqu'au déploiement et l'erreur de suivi cumulée, avec et sans checkpoint.
- **Mesures** : θ ancienne / nouvelle loi, temps CVM, erreur de suivi supplémentaire, gains appariés
- **Origine** : nouveau
- **Profil** : complet · durée 434.4 s · 2026-12-19T12:58:21
- **Verdict** : OK

**Résultat clé** : après un changement du procédé : temps jusqu'à la nouvelle loi 18.2 ± 9.4 %, erreur de suivi 18.1 ± 14.3 % grâce au checkpoint ; loi identique 300/300 ; 9 nouvelles lois instables à long terme

Procédé modifié : m = 1.0, k = 4.0, c = 0.3 (raideur doublée). Ancienne loi = loi GP de GP-01 apprise sur le procédé nominal ; nouvelle loi = GP relancé sur le procédé modifié, sur une CVM en panne (η = 0,05, 300 runs appariés). Erreur de suivi supplémentaire = IAE avec l'ancienne loi jusqu'au déploiement − IAE avec déploiement immédiat, sur le même horizon max(T) + 20 s pour chaque paire.

θ sur le procédé modifié : ancienne loi 0.3293 ± 0.0115 (0 divergences), nouvelle loi 0.2088 ± 0.0049 ; nouvelle loi meilleure pour 271/300 runs. Loi identique avec et sans checkpoint : 300/300.

| Stratégie | Temps jusqu'au déploiement (s) | 99ᵉ centile (s) | Éval. recalculées | Erreur de suivi supplémentaire (IAE)ᵃ | Médiane IAEᵃ | 99ᵉ centile IAEᵃ |
|---|---|---|---|---|---|---|
| aucun | 19.09 ± 2.42 | 128.8 | 439 ± 131 | 5.12 ± 0.91 | 3.35 | 37.8 |
| young | 15.62 ± 1.04 | 50.4 | 146 ± 32 | 4.19 ± 0.54 | 3.36 | 19.8 |

ᵃ Sur les 291 runs dont la nouvelle loi reste stable à long terme (200 s). 9 nouvelles lois, bonnes sur l'horizon d'optimisation de 10 s, dérivent sur 200 s : les déployer dégrade la commande, avec ou sans checkpoint.

Gains appariés du checkpoint : temps 18.2 ± 9.4 % ; évaluations recalculées 66.7 ± 27.1 % ; erreur de suivi 18.1 ± 14.3 %.

## Graphiques

![reoptimisation.png](GC-11/reoptimisation.png)

## AR-01 — Génération de la loi (Table 3)

- **Domaine / cas** : Article — reproduction des tables de l'article / réplication
- **But** : Rejouer la génération de la Table 3 (GP graine 43, population 40, 50 générations ; PID-DE) et comparer aux valeurs publiées.
- **Mesures** : θ GP, θ PID-DE, loi obtenue
- **Origine** : article (Table 3, éq. 21)
- **Profil** : complet · durée 4.8 s · 2026-12-12T12:40:02
- **Verdict** : ÉCART

**Résultat clé** : 1/3 valeurs de l'article reproduites à la précision publiée, 1 à moins de 1 %, 1 en écart

| Élément | Grandeur | Article | Campagne | Écart | Écart (%) | Statut |
|---|---|---|---|---|---|---|
| GP (graine 43, population 40, 50 générations) | θ | 0.0876255 | 0.111075 | 0.0234494 | 26.76 | ÉCART |
| PID-DE | θ | 0.0778892 | 0.0778895 | 3.05e-07 | 0 | PROCHE (< 1 %) |
| Loi GP (21) de l'article, rejouée | θ | 0.0876255 | 0.0876255 | 4.2e-08 | 0 | REPRODUIT |

Loi GP obtenue (graine 43) : `((2.94 / (tan((α1 - -3.76)) + α0)) - α1)` — 10 générations, stagnation (8 générations sans amélioration).

Loi PID-DE obtenue : `(((7.24 × e) + (2.76 × ∫e)) + (3.41 × ė))`.

La loi GP dépend de la version du simulateur et de la plateforme (bibliothèque mathématique) : une graine identique ne redonne pas la loi (21). La loi (21) elle-même est rejouée exactement (troisième ligne).


## AR-02 — Performance nominale (Table 4, Fig. 11)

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

![effort_nominal.png](AR-02/effort_nominal.png)

## AR-03 — Perturbation à 6 s (Table 5, Fig. 12)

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

![perturbation.png](AR-03/perturbation.png)

## AR-04 — Bruit de mesure 10 % (Table 6, Fig. 13)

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


## AR-05 — Avec et sans checkpoint (Table 7, Fig. 14)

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

![avec_sans_checkpoint.png](AR-05/avec_sans_checkpoint.png)

## AR-06 — Taux de panne (Table 8, Fig. 15)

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

![taux_de_panne.png](AR-06/taux_de_panne.png)

## AR-07 — Coût de sauvegarde (Table 9, Fig. 16)

- **Domaine / cas** : Article — reproduction des tables de l'article / réplication
- **But** : Vérifier que le simulateur reproduit la Table 9 (φc de 0,1 à 10 s).
- **Mesures** : K*, Iopt, MC K*, MC Young, gain
- **Origine** : article (Table 9, Fig. 16)
- **Profil** : complet · durée 5.1 s · 2026-12-12T12:40:14
- **Verdict** : REPRODUIT

**Résultat clé** : 25/25 valeurs de l'article reproduites à la précision publiée, 0 à moins de 1 %, 0 en écart

| Élément | Grandeur | Article | Campagne | Écart | Écart (%) | Statut |
|---|---|---|---|---|---|---|
| φc = 0.1 s | K* | 16 | 16 | 0 | 0 | REPRODUIT |
| φc = 0.1 s | Iopt (s) | 1.88 | 1.875 | -0.005 | -0.27 | REPRODUIT |
| φc = 0.1 s | MC K* (s) | 37.74 | 37.7407 | 0.0007 | 0 | REPRODUIT |
| φc = 0.1 s | MC Young (s) | 37.74 | 37.7407 | 0.0007 | 0 | REPRODUIT |
| φc = 0.1 s | Gain K* (%) | 51.04 | 51.0379 | -0.0021 | -0 | REPRODUIT |
| φc = 0.5 s | K* | 7 | 7 | 0 | 0 | REPRODUIT |
| φc = 0.5 s | Iopt (s) | 4.29 | 4.2857 | -0.0043 | -0.1 | REPRODUIT |
| φc = 0.5 s | MC K* (s) | 42.63 | 42.6331 | 0.0031 | 0.01 | REPRODUIT |
| φc = 0.5 s | MC Young (s) | 42.63 | 42.6331 | 0.0031 | 0.01 | REPRODUIT |
| φc = 0.5 s | Gain K* (%) | 44.69 | 44.6938 | 0.0038 | 0.01 | REPRODUIT |
| φc = 1.0 s | K* | 5 | 5 | 0 | 0 | REPRODUIT |
| φc = 1.0 s | Iopt (s) | 6 | 6 | 0 | 0 | REPRODUIT |
| φc = 1.0 s | MC K* (s) | 46.19 | 46.1891 | -0.0009 | -0 | REPRODUIT |
| φc = 1.0 s | MC Young (s) | 46.06 | 46.0586 | -0.0014 | -0 | REPRODUIT |
| φc = 1.0 s | Gain K* (%) | 40.08 | 40.0752 | -0.0048 | -0.01 | REPRODUIT |
| φc = 5.0 s | K* | 3 | 3 | 0 | 0 | REPRODUIT |
| φc = 5.0 s | Iopt (s) | 10 | 10 | 0 | 0 | REPRODUIT |
| φc = 5.0 s | MC K* (s) | 67.46 | 67.46 | -0 | -0 | REPRODUIT |
| φc = 5.0 s | MC Young (s) | 68.67 | 68.6716 | 0.0016 | 0 | REPRODUIT |
| φc = 5.0 s | Gain K* (%) | 12.48 | 12.4805 | 0.0005 | 0 | REPRODUIT |
| φc = 10.0 s | K* | 2 | 2 | 0 | 0 | REPRODUIT |
| φc = 10.0 s | Iopt (s) | 15 | 15 | 0 | 0 | REPRODUIT |
| φc = 10.0 s | MC K* (s) | 86.49 | 86.4911 | 0.0011 | 0 | REPRODUIT |
| φc = 10.0 s | MC Young (s) | 77.08 | 77.0751 | -0.0049 | -0.01 | REPRODUIT |
| φc = 10.0 s | Gain K* (%) | -12.21 | -12.2081 | 0.0019 | -0.02 | REPRODUIT |

## Graphiques

![cout_sauvegarde.png](AR-07/cout_sauvegarde.png)

## AR-08 — Fiabilité de la restauration (Table 10, Fig. 17)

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

![fiabilite_restauration.png](AR-08/fiabilite_restauration.png)

## AR-09 — Modèle contre Monte-Carlo (Table 11, Fig. 18)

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

![modele_contre_mc.png](AR-09/modele_contre_mc.png)

## A-01 — Ligne de base : GP standard de l'article

- **Domaine / cas** : Référence : GP de l'article / référence
- **But** : Établir la référence de toute la campagne : GP de l'article, sans aucune modification, sur 30 graines (population 40, 50 générations), comparé au PID optimisé par évolution différentielle (PID-DE).
- **Mesures** : θ, IAE, dépassement, erreur finale, énergie ∫σ², chatter, évaluations, générations, raison d'arrêt
- **Origine** : plant masse-ressort de l'article (m = 1, k = 2, c = 0,3), graines 43 à 72, PID-DE de même budget
- **Profil** : complet · durée 30.7 s · 2026-12-19T12:58:53
- **Verdict** : OK

**Résultat clé** : GP standard : θ médian 0.1079, moyen 0.1191 ± 0.0131 ; PID-DE 0.0779 ± 0.0000 (30 graines)

GP de l'article sans modification (population 40, 50 générations, arrêt par stagnation), graines 43 à 72. Moyenne ± IC95.

| Méthode | θ | IAE | Dépassement (%) | Erreur finale | Énergie ∫σ² | Chatter | Évaluations |
|---|---|---|---|---|---|---|---|
| GP | 0.1191 ± 0.0131 | 1.93 ± 0.28 | 14.73 ± 5.00 | 0.1170 ± 0.0325 | 31.50 ± 2.53 | 1.52 ± 1.50 | 944 ± 178 |
| PID-DE | 0.0779 ± 0.0000 | 0.67 ± 0.01 | 0.45 ± 0.26 | 0.0052 ± 0.0006 | 43.88 ± 0.22 | 1.17 ± 0.02 | — |

θ* (θ médian de GP) = 0.1079 : cible utilisée par B-02, B-03 et D. Raisons d'arrêt de GP : {'stagnation (8 générations sans amélioration)': 30}.

## Graphiques

![graphique.png](A-01/graphique.png)

## A-02 — Non-régression du GP standard

- **Domaine / cas** : Référence : GP de l'article / validation
- **But** : Vérifier que l'ajout des variantes ne modifie pas GP : la fabrique make_engine('standard') et le moteur hybride sans enrichissement donnent, graine par graine, exactement la même loi et le même θ que le GPEngine d'origine.
- **Mesures** : loi et θ identiques (verdict par graine)
- **Origine** : mêmes graines que A-01 ; trois chemins de code comparés
- **Profil** : complet · durée 57.3 s · 2026-12-12T12:41:47
- **Verdict** : OK

**Résultat clé** : GP standard inchangé : fabrique 30/30, moteur hybride sans enrichissement 30/30 graines identiques

Trois chemins de code exécutés avec la même graine : GPEngine (article), make_engine('standard') et HybridGPEngine sans M, R ni C. Identique = même loi, même θ, même nombre d'évaluations.

| Graine | θ GPEngine | θ fabrique | θ hybride sans enrichissement | Identiques |
|---|---|---|---|---|
| 43 | 0.111075 | 0.111075 | 0.111075 | oui |
| 44 | 0.104355 | 0.104355 | 0.104355 | oui |
| 45 | 0.098888 | 0.098888 | 0.098888 | oui |
| 46 | 0.096941 | 0.096941 | 0.096941 | oui |
| 47 | 0.092956 | 0.092956 | 0.092956 | oui |
| 48 | 0.126047 | 0.126047 | 0.126047 | oui |
| 49 | 0.119535 | 0.119535 | 0.119535 | oui |
| 50 | 0.099339 | 0.099339 | 0.099339 | oui |
| 51 | 0.094418 | 0.094418 | 0.094418 | oui |
| 52 | 0.090346 | 0.090346 | 0.090346 | oui |
| 53 | 0.109641 | 0.109641 | 0.109641 | oui |
| 54 | 0.102570 | 0.102570 | 0.102570 | oui |
| 55 | 0.097853 | 0.097853 | 0.097853 | oui |
| 56 | 0.095780 | 0.095780 | 0.095780 | oui |
| 57 | 0.219524 | 0.219524 | 0.219524 | oui |
| 58 | 0.095236 | 0.095236 | 0.095236 | oui |
| 59 | 0.218676 | 0.218676 | 0.218676 | oui |
| 60 | 0.106181 | 0.106181 | 0.106181 | oui |
| 61 | 0.112019 | 0.112019 | 0.112019 | oui |
| 62 | 0.213111 | 0.213111 | 0.213111 | oui |
| 63 | 0.096975 | 0.096975 | 0.096975 | oui |
| 64 | 0.155064 | 0.155064 | 0.155064 | oui |
| 65 | 0.113622 | 0.113622 | 0.113622 | oui |
| 66 | 0.124542 | 0.124542 | 0.124542 | oui |
| 67 | 0.116730 | 0.116730 | 0.116730 | oui |
| 68 | 0.086889 | 0.086889 | 0.086889 | oui |
| 69 | 0.141157 | 0.141157 | 0.141157 | oui |
| 70 | 0.119939 | 0.119939 | 0.119939 | oui |
| 71 | 0.093141 | 0.093141 | 0.093141 | oui |
| 72 | 0.120638 | 0.120638 | 0.120638 | oui |


## A-03 — Constitution de la base de cas (SVM)

- **Domaine / cas** : Référence : GP de l'article / référence
- **But** : Construire la base de cas utilisée par C : plants historiques du même type (m, k, c tirés à ×/÷ 1,5 du nominal), une loi GP standard et les 10 meilleures lois de la population finale par plant, stockées en JSON comme dans une SVM.
- **Mesures** : nombre de cas, θ de chaque cas, distance au procédé nominal, taille (Ko)
- **Origine** : 20 plants historiques (graine 2024), GP standard graine 43
- **Profil** : complet · durée 15.0 s · 2026-12-12T12:42:02
- **Verdict** : OK

**Résultat clé** : 20 cas stockés (41 Ko) ; distance au procédé nominal de 0.114 à 0.325

Plants historiques masse-ressort : m, k, c tirés log-uniformément à ×/÷ 1,5 du nominal (graine 2024), hors d'un voisinage de 5 % du procédé nominal. Pour chacun : GP standard (graine 43), meilleure loi et 10 meilleures lois de la population finale. Distance = moyenne quadratique des log-rapports des paramètres.

| Cas | m | k | c | θ | Distance au nominal |
|---|---|---|---|---|---|
| H01 | 0.976 | 2.4067 | 0.2559 | 0.2283 | 0.142 |
| H02 | 1.369 | 1.8594 | 0.3576 | 0.1362 | 0.212 |
| H03 | 0.8266 | 1.6266 | 0.3866 | 0.1025 | 0.219 |
| H04 | 0.9986 | 1.8681 | 0.3609 | 0.0953 | 0.114 |
| H05 | 1.456 | 1.7138 | 0.354 | 0.2254 | 0.253 |
| H06 | 1.0158 | 2.4127 | 0.4499 | 0.1080 | 0.258 |
| H07 | 0.7881 | 2.4546 | 0.2924 | 0.1353 | 0.182 |
| H08 | 1.1847 | 2.704 | 0.2256 | 0.1176 | 0.259 |
| H09 | 0.7921 | 1.8621 | 0.2097 | 0.0914 | 0.250 |
| H10 | 0.8851 | 1.8692 | 0.2212 | 0.2168 | 0.193 |
| H11 | 1.2183 | 2.4751 | 0.2745 | 0.1179 | 0.175 |
| H12 | 0.8821 | 1.5696 | 0.2827 | 0.1024 | 0.161 |
| H13 | 0.8617 | 1.5861 | 0.4043 | 0.1480 | 0.234 |
| H14 | 0.8028 | 1.3778 | 0.2401 | 0.0839 | 0.281 |
| H15 | 0.6772 | 2.6898 | 0.3965 | 0.1192 | 0.325 |
| H16 | 0.8636 | 2.9051 | 0.384 | 0.1275 | 0.272 |
| H17 | 0.938 | 1.4601 | 0.3989 | 0.1841 | 0.248 |
| H18 | 1.0904 | 1.6075 | 0.4482 | 0.1137 | 0.269 |
| H19 | 0.8968 | 1.572 | 0.2984 | 0.1069 | 0.153 |
| H20 | 1.3138 | 1.4953 | 0.2738 | 0.1226 | 0.236 |

## Graphiques

![graphique.png](A-03/graphique.png)

## B-01 — Qualité nominale des lois par variante (ablation)

- **Domaine / cas** : Qualité et fiabilité de la recherche / qualité
- **But** : Comparer les huit configurations (GP et ses variantes seules ou combinées) dans les conditions de l'article : même population, mêmes générations, même arrêt par stagnation, mêmes graines.
- **Mesures** : θ, IAE, dépassement, erreur finale, énergie, chatter, évaluations, temps de calcul ; lois (laws.json)
- **Origine** : 8 configurations × 30 graines appariées, plant nominal, base de cas A-03
- **Profil** : complet · durée 170.5 s · 2026-12-19T13:01:45
- **Verdict** : OK

**Résultat clé** : meilleur θ médian : GP-MCR (0.0899, -16.7 % vs GP 0.1079)

Huit configurations, 30 graines appariées, conditions de l'article (population 40, 50 générations, arrêt par stagnation). p = test de Wilcoxon apparié bilatéral contre GP (non corrigé ; correction de Holm en F-02). Évaluations = coût total, DE comprise.

| Configuration | θ médian | Δ médiane vs GP | Runs meilleurs que GP | p (Wilcoxon) | θ moyen ± IC95 | IAE | Énergie | Chatter | Évaluations |
|---|---|---|---|---|---|---|---|---|---|
| GP | 0.1079 | — | — | — | 0.1191 ± 0.0131 | 1.93 ± 0.28 | 31.50 ± 2.53 | 1.52 ± 1.50 | 944 ± 178 |
| GP-M | 0.0976 | -9.6 % | 18/30 | 0.11 | 0.1076 ± 0.0102 | 1.64 ± 0.26 | 32.55 ± 2.05 | 0.94 ± 0.88 | 1634 ± 355 |
| GP-R | 0.1087 | +0.7 % | 14/30 | 0.819 | 0.1214 ± 0.0128 | 1.92 ± 0.27 | 31.40 ± 2.22 | 0.44 ± 0.18 | 857 ± 152 |
| GP-C | 0.0932 | -13.6 % | 28/30 | 3.34e-06 | 0.0917 ± 0.0020 | 1.31 ± 0.11 | 35.71 ± 2.12 | 0.78 ± 0.18 | 815 ± 132 |
| GP-MR | 0.1174 | +8.8 % | 11/30 | 0.103 | 0.1388 ± 0.0174 | 2.19 ± 0.36 | 29.80 ± 2.12 | 0.34 ± 0.11 | 1012 ± 225 |
| GP-MC | 0.0900 | -16.6 % | 27/30 | 3.34e-06 | 0.0888 ± 0.0010 | 1.14 ± 0.06 | 35.14 ± 0.67 | 0.81 ± 0.06 | 1300 ± 216 |
| GP-CR | 0.0900 | -16.6 % | 27/30 | 7.33e-06 | 0.0900 ± 0.0017 | 1.28 ± 0.10 | 35.12 ± 1.33 | 0.81 ± 0.16 | 1028 ± 188 |
| GP-MCR | 0.0899 | -16.7 % | 29/30 | 2.48e-06 | 0.0880 ± 0.0016 | 1.20 ± 0.08 | 35.43 ± 1.08 | 0.82 ± 0.10 | 1700 ± 318 |

## Graphiques

![graphique.png](B-01/graphique.png)

## B-02 — Convergence à budget d'évaluations égal

- **Domaine / cas** : Qualité et fiabilité de la recherche / qualité
- **But** : Rendre la comparaison équitable : chaque configuration dispose du même nombre d'évaluations de θ (3 000), arrêt par stagnation désactivé ; courbe θ(évaluations) et nombre d'évaluations pour atteindre une cible.
- **Mesures** : θ final, θ(évaluations) médian, aire sous la courbe, évaluations pour atteindre la cible θ*
- **Origine** : cible θ* = θ médian de GP en A-01 ; 8 configurations × 30 graines
- **Profil** : complet · durée 452.5 s · 2026-12-19T13:09:21
- **Verdict** : OK

**Résultat clé** : à budget égal (3000 évaluations) : meilleur GP-CR θ médian 0.0813 (-9.5 % vs GP) ; cible θ* = 0.1079 atteinte par GP 29/30

Budget de 3000 évaluations de θ pour chaque configuration, arrêt par stagnation désactivé ; 30 graines appariées. Cible θ* = θ médian de GP en A-01 (0.1079). Aire = moyenne du meilleur θ sur la grille d'évaluations (plus bas = convergence plus rapide).

| Configuration | θ final médian | Δ vs GP | p (Wilcoxon) | Aire θ(évaluations) Δ vs GP | Cible atteinte | Évaluations médianes jusqu'à la cible |
|---|---|---|---|---|---|---|
| GP | 0.0899 | — | — | — | 29/30 | 852 |
| GP-M | 0.0921 | +2.4 % | 0.355 | +1.7 % | 27/30 | 995 |
| GP-R | 0.0861 | -4.3 % | 0.537 | +1.4 % | 29/30 | 740 |
| GP-C | 0.0822 | -8.6 % | 0.000167 | -19.1 % | 30/30 | 65 |
| GP-MR | 0.1044 | +16.1 % | 1.56e-05 | +9.7 % | 16/30 | 2188 |
| GP-MC | 0.0883 | -1.9 % | 0.0532 | -18.0 % | 30/30 | 185 |
| GP-CR | 0.0813 | -9.5 % | 0.00203 | -19.5 % | 30/30 | 65 |
| GP-MCR | 0.0874 | -2.8 % | 0.0237 | -18.2 % | 30/30 | 65 |

## Graphiques

![graphique.png](B-02/graphique.png)

## B-03 — Fiabilité : dispersion entre exécutions et pire cas

- **Domaine / cas** : Qualité et fiabilité de la recherche / qualité
- **But** : Mesurer la limite L3 : dispersion de θ entre graines, pire run, probabilité d'obtenir une loi de bonne qualité, à partir des runs de B-01.
- **Mesures** : écart-type, écart interquartile, 90ᵉ centile et pire θ, P(θ ≤ θ*), taux d'arrêt par stagnation
- **Origine** : réanalyse de B-01
- **Profil** : complet · durée 0.0 s · 2026-12-19T13:09:22
- **Verdict** : OK

**Résultat clé** : dispersion plus faible que GP (écart interquartile et 90ᵉ centile) : GP-M, GP-C, GP-MC, GP-CR, GP-MCR

Réanalyse des runs de B-01. θ* = 0.1079. Une variante est plus fiable si son écart interquartile et son 90ᵉ centile sont tous deux plus bas que ceux de GP.

| Configuration | θ médian | Écart-type | Écart interquartile | 90ᵉ centile | Pire θ | P(θ ≤ θ*) | Arrêts par stagnation |
|---|---|---|---|---|---|---|---|
| GP | 0.1079 | 0.0366 | 0.0237 | 0.1551 | 0.2195 | 50 % | 0 % |
| GP-M | 0.0976 | 0.0285 | 0.0207 | 0.1421 | 0.2195 | 70 % | 0 % |
| GP-R | 0.1087 | 0.0359 | 0.0338 | 0.1675 | 0.2295 | 50 % | 0 % |
| GP-C | 0.0932 | 0.0057 | 0.0094 | 0.0981 | 0.0981 | 100 % | 0 % |
| GP-MR | 0.1174 | 0.0485 | 0.0789 | 0.2131 | 0.2289 | 40 % | 0 % |
| GP-MC | 0.0900 | 0.0028 | 0.0026 | 0.0904 | 0.0935 | 100 % | 0 % |
| GP-CR | 0.0900 | 0.0046 | 0.0060 | 0.0955 | 0.0981 | 100 % | 0 % |
| GP-MCR | 0.0899 | 0.0045 | 0.0026 | 0.0925 | 0.0973 | 100 % | 0 % |

## Graphiques

![graphique.png](B-03/graphique.png)

## B-04 — Sensibilité aux hyperparamètres des variantes

- **Domaine / cas** : Qualité et fiabilité de la recherche / qualité
- **But** : Vérifier que le gain d'une variante ne tient pas à un réglage particulier : un paramètre varié à la fois autour du réglage nominal (M : période et budget DE ; R : exploration ε ; C : nombre de cas k et part de la population issue des cas).
- **Mesures** : θ médian et évaluations pour chaque réglage
- **Origine** : M : période {2, 5, 10}, budget {30, 60, 120} ; R : ε {0,05 ; 0,15 ; 0,3} ; C : k {1, 3, 5}, part {0,25 ; 0,5 ; 0,75}
- **Profil** : complet · durée 141.8 s · 2026-12-12T12:54:36
- **Verdict** : OK

**Résultat clé** : conclusion indépendante du réglage pour 3/5 paramètres (rl_epsilon, cbl_k, cbl_fraction)

Un paramètre varié à la fois autour du réglage nominal (en gras dans le plan), 15 graines ; GP standard sur les mêmes graines : θ médian 0.0993. « Indépendante du réglage » = la variante reste du même côté de GP pour toutes les valeurs.

| Variante | Paramètre | Valeur | θ médian | Δ vs GP | Évaluations médianes |
|---|---|---|---|---|---|
| GP-M | memetic_period | 2 | 0.1089 | +9.6 % | 1835 |
| GP-M | memetic_period | 5 | 0.0945 | -4.9 % | 1130 |
| GP-M | memetic_period | 10 | 0.0998 | +0.4 % | 725 |
| GP-M | memetic_budget | 30 | 0.0976 | -1.8 % | 875 |
| GP-M | memetic_budget | 60 | 0.0945 | -4.9 % | 1130 |
| GP-M | memetic_budget | 120 | 0.1011 | +1.8 % | 1250 |
| GP-R | rl_epsilon | 0.05 | 0.1052 | +5.9 % | 740 |
| GP-R | rl_epsilon | 0.15 | 0.1106 | +11.3 % | 740 |
| GP-R | rl_epsilon | 0.3 | 0.1195 | +20.3 % | 650 |
| GP-C | cbl_k | 1 | 0.0932 | -6.2 % | 605 |
| GP-C | cbl_k | 3 | 0.0906 | -8.8 % | 785 |
| GP-C | cbl_k | 5 | 0.0937 | -5.7 % | 650 |
| GP-C | cbl_fraction | 0.25 | 0.0971 | -2.3 % | 560 |
| GP-C | cbl_fraction | 0.5 | 0.0906 | -8.8 % | 785 |
| GP-C | cbl_fraction | 0.75 | 0.0934 | -6.0 % | 695 |

## Graphiques

![graphique.png](B-04/graphique.png)

## B-05 — Effet du budget de calcul

- **Domaine / cas** : Qualité et fiabilité de la recherche / qualité
- **But** : Situer l'intérêt des variantes selon la puissance disponible sur la CVM : budgets d'évaluations de 500 à 4 000 pour GP et les variantes seules et complète.
- **Mesures** : θ médian ± IC95 selon le budget
- **Origine** : budgets {500, 1000, 2000, 4000} évaluations ; GP, GP-M, GP-R, GP-C, GP-MCR
- **Profil** : complet · durée 357.0 s · 2026-12-12T13:00:35
- **Verdict** : OK

**Résultat clé** : budget à partir duquel la variante bat GP : GP-M 500, GP-R 4000, GP-C 500, GP-MCR 500

θ médian selon le budget d'évaluations (15 graines, arrêt par stagnation désactivé).

| Configuration | 500 év. | 1000 év. | 2000 év. | 4000 év. |
|---|---|---|---|---|
| GP | 0.1195 | 0.0999 | 0.0903 | 0.0859 |
| GP-M | 0.1124 | 0.1021 | 0.0933 | 0.0891 |
| GP-R | 0.1403 | 0.1068 | 0.0930 | 0.0831 |
| GP-C | 0.0943 | 0.0906 | 0.0866 | 0.0796 |
| GP-MCR | 0.0902 | 0.0892 | 0.0883 | 0.0883 |

## Graphiques

![graphique.png](B-05/graphique.png)

## B-06 — Complexité des lois (bloat) et lisibilité

- **Domaine / cas** : Qualité et fiabilité de la recherche / qualité
- **But** : Mesurer la limite L4 : taille, profondeur et nombre de constantes des lois produites, rapportés à leur qualité ; une loi plus courte est plus facile à vérifier et à déployer.
- **Mesures** : nœuds, profondeur, constantes, θ par nœud
- **Origine** : réanalyse des lois de B-01
- **Profil** : complet · durée 0.0 s · 2026-12-12T13:00:36
- **Verdict** : OK

**Résultat clé** : taille médiane des lois : GP 10 nœuds ; aussi courtes et meilleures : GP-M, GP-C

Réanalyse des lois de B-01 (médianes par configuration).

| Configuration | Nœuds | Profondeur | Constantes | Nœuds max | θ médian |
|---|---|---|---|---|---|
| GP | 10 | 5 | 1 | 19 | 0.1079 |
| GP-M | 8 | 4 | 1 | 32 | 0.0976 |
| GP-R | 9 | 4 | 1 | 17 | 0.1087 |
| GP-C | 10 | 6 | 1 | 32 | 0.0932 |
| GP-MR | 6 | 4 | 1 | 17 | 0.1174 |
| GP-MC | 16 | 7 | 2 | 19 | 0.0900 |
| GP-CR | 14 | 6 | 1 | 26 | 0.0900 |
| GP-MCR | 16 | 7 | 2 | 18 | 0.0899 |

## Graphiques

![graphique.png](B-06/graphique.png)

## C-01 — Robustesse au bruit de mesure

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

![graphique.png](C-01/graphique.png)

## C-02 — Rejet de perturbation

- **Domaine / cas** : Robustesse des lois produites / robustesse
- **But** : Mesurer le retour à la consigne après un choc sur la position en régime établi.
- **Mesures** : temps de retour dans la bande des 5 %, écart maximal, IAE après le choc
- **Origine** : lois de B-01 ; chocs {0,2 ; 0,5 ; 1} à t = 10 s, simulation de 25 s
- **Profil** : complet · durée 7.6 s · 2026-12-12T13:00:59
- **Verdict** : OK

**Résultat clé** : choc 0,5 : temps de retour médian GP 15.00 s ; plus lent que GP : aucune variante

Choc sur la position à t = 10 s, simulation de 25 s, lois de B-01 (médianes).

| Configuration | Choc | Temps de retour (s) | Écart maximal | IAE après |
|---|---|---|---|---|
| GP | 0.2 | 15.00 | 0.312 | 1.630 |
| GP | 0.5 | 15.00 | 0.612 | 1.913 |
| GP | 1.0 | 15.00 | 1.112 | 2.553 |
| GP-M | 0.2 | 15.00 | 0.270 | 1.156 |
| GP-M | 0.5 | 15.00 | 0.561 | 1.376 |
| GP-M | 1.0 | 15.00 | 1.071 | 1.978 |
| GP-R | 0.2 | 15.00 | 0.289 | 1.477 |
| GP-R | 0.5 | 15.00 | 0.582 | 1.677 |
| GP-R | 1.0 | 15.00 | 1.082 | 2.068 |
| GP-C | 0.2 | 15.00 | 0.253 | 0.912 |
| GP-C | 0.5 | 15.00 | 0.553 | 1.142 |
| GP-C | 1.0 | 15.00 | 1.053 | 1.671 |
| GP-MR | 0.2 | 15.00 | 0.319 | 1.443 |
| GP-MR | 0.5 | 15.00 | 0.584 | 2.004 |
| GP-MR | 1.0 | 15.00 | 1.084 | 2.696 |
| GP-MC | 0.2 | 15.00 | 0.252 | 1.034 |
| GP-MC | 0.5 | 15.00 | 0.552 | 1.386 |
| GP-MC | 1.0 | 15.00 | 1.052 | 1.444 |
| GP-CR | 0.2 | 15.00 | 0.265 | 1.129 |
| GP-CR | 0.5 | 15.00 | 0.565 | 1.330 |
| GP-CR | 1.0 | 15.00 | 1.065 | 1.710 |
| GP-MCR | 0.2 | 15.00 | 0.253 | 1.022 |
| GP-MCR | 0.5 | 15.00 | 0.553 | 1.464 |
| GP-MCR | 1.0 | 15.00 | 1.053 | 1.504 |

## Graphiques

![graphique.png](C-02/graphique.png)

## C-03 — Tolérance au retard réseau de l'edge

- **Domaine / cas** : Robustesse des lois produites / robustesse
- **But** : Mesurer la tolérance des lois au retard aller-retour plant–CVM.
- **Mesures** : IAE, dépassement, part de lois instables
- **Origine** : lois de B-01 ; retard {0, 50, 100, 200, 400} ms
- **Profil** : complet · durée 6.7 s · 2026-12-12T13:01:07
- **Verdict** : À DISCUTER

**Résultat clé** : lois instables à 200 ms : GP 0 % ; plus que GP : GP-M, GP-R, GP-C, GP-MR, GP-MC, GP-CR, GP-MCR

Retard aller-retour plant–CVM, simulation de 15 s ; instable = divergence ou IAE > 50.

| Configuration | Instables 0 ms | Instables 50 ms | Instables 100 ms | Instables 200 ms | Instables 400 ms | IAE médian 200 ms |
|---|---|---|---|---|---|---|
| GP | 0 % | 0 % | 0 % | 0 % | 13 % | 2.581 |
| GP-M | 0 % | 0 % | 3 % | 7 % | 13 % | 2.191 |
| GP-R | 0 % | 0 % | 3 % | 3 % | 10 % | 2.572 |
| GP-C | 0 % | 3 % | 17 % | 20 % | 33 % | 2.504 |
| GP-MR | 0 % | 0 % | 3 % | 7 % | 20 % | 3.821 |
| GP-MC | 0 % | 0 % | 0 % | 17 % | 30 % | 1.674 |
| GP-CR | 0 % | 0 % | 3 % | 13 % | 40 % | 2.286 |
| GP-MCR | 0 % | 0 % | 3 % | 27 % | 37 % | 1.804 |

## Graphiques

![graphique.png](C-03/graphique.png)

## C-04 — Sensibilité aux variations du procédé

- **Domaine / cas** : Robustesse des lois produites / robustesse
- **But** : Mesurer la dégradation d'une loi apprise sur le procédé nominal quand m, k ou c changent (motive la ré-optimisation en ligne de l'axe D).
- **Mesures** : θ, IAE, part de lois divergentes
- **Origine** : lois de B-01 ; m, k, c × {0,5 ; 0,75 ; 1,5 ; 2}
- **Profil** : complet · durée 8.6 s · 2026-12-12T13:01:16
- **Verdict** : OK

**Résultat clé** : θ relatif médian hors nominal : GP ×1.04 ; plus sensibles que GP : aucune variante

Lois de B-01 appliquées au procédé modifié (un paramètre à la fois). θ relatif = θ sur le procédé modifié / θ sur le procédé nominal, pour la même loi.

| Configuration | θ relatif médian | Part de divergences |
|---|---|---|
| GP | ×1.04 | 0.0 % |
| GP-M | ×1.08 | 0.0 % |
| GP-R | ×1.04 | 0.0 % |
| GP-C | ×1.05 | 0.0 % |
| GP-MR | ×1.11 | 0.0 % |
| GP-MC | ×1.06 | 0.0 % |
| GP-CR | ×1.02 | 0.0 % |
| GP-MCR | ×1.04 | 0.0 % |

## Graphiques

![graphique.png](C-04/graphique.png)

## C-05 — Stabilité sur un horizon long

- **Domaine / cas** : Robustesse des lois produites / robustesse
- **But** : Vérifier que les lois, optimisées sur 10 s, restent stables sur 200 s (une loi qui dérive ne doit pas être déployée).
- **Mesures** : erreur moyenne des 10 dernières secondes à 10 s et à 200 s, part de lois instables
- **Origine** : lois de B-01 ; critère : erreur à 200 s ≤ max(0,2 ; 3 × erreur à 10 s)
- **Profil** : complet · durée 8.2 s · 2026-12-19T13:09:45
- **Verdict** : À DISCUTER

**Résultat clé** : lois stables sur 200 s : GP 100 % ; moins que GP : GP-R, GP-MR

Erreur moyenne des 10 dernières secondes sur 10 s et sur 200 s ; stable si l'erreur à 200 s ≤ max(0,2 ; 3 × erreur à 10 s). Une loi instable ne doit pas être déployée (règle de remplacement de D-04).

| Configuration | Lois stables | Erreur médiane 10 s | Erreur médiane 200 s |
|---|---|---|---|
| GP | 100 % | 0.1881 | 0.0884 |
| GP-M | 100 % | 0.1397 | 0.0686 |
| GP-R | 97 % | 0.1652 | 0.0893 |
| GP-C | 100 % | 0.1343 | 0.0535 |
| GP-MR | 90 % | 0.1995 | 0.1364 |
| GP-MC | 100 % | 0.1083 | 0.0525 |
| GP-CR | 100 % | 0.1343 | 0.0650 |
| GP-MCR | 100 % | 0.1098 | 0.0534 |

## Graphiques

![graphique.png](C-05/graphique.png)

## C-06 — Généralité sur d'autres procédés

- **Domaine / cas** : Robustesse des lois produites / robustesse
- **But** : Vérifier que les constats valent pour d'autres procédés : moteur à courant continu, procédé instable, réservoir non linéaire (GP et variantes seules, sans base de cas pour ces procédés).
- **Mesures** : θ, IAE, dépassement, énergie, divergences
- **Origine** : 3 procédés × GP, GP-M, GP-R, GP-MR × 10 graines
- **Profil** : complet · durée 91.8 s · 2026-12-12T13:02:57
- **Verdict** : À DISCUTER

**Résultat clé** : meilleure configuration par procédé : Moteur à courant continu GP-M, Procédé instable GP-MR, Réservoir non linéaire GP-R

GP et variantes M, R, MR sur trois autres procédés (10 graines ; la base de cas ne contient que des masse-ressort, C n'est donc pas évalué ici).

| Procédé | GP | GP-M | GP-R | GP-MR | Classement |
|---|---|---|---|---|---|
| Moteur à courant continu | 0.0283 | 0.0232 | 0.0287 | 0.0296 | GP-M < GP < GP-R < GP-MR |
| Procédé instable | 0.0093 | 0.0082 | 0.0087 | 0.0082 | GP-MR < GP-M < GP-R < GP |
| Réservoir non linéaire | 0.0142 | 0.0133 | 0.0117 | 0.0133 | GP-R < GP-M < GP-MR < GP |

## Graphiques

![graphique.png](C-06/graphique.png)

## D-01 — Ré-optimisation après un changement du procédé

- **Domaine / cas** : Ré-optimisation en ligne / ré-optimisation
- **But** : Reproduire le scénario de l'article (section 4.1) : le procédé change (raideur doublée), la loi en place se dégrade, GP ré-optimise. Comparer le démarrage à froid, le démarrage depuis la population stockée (article) et l'initialisation à base de cas, avec et sans M et R.
- **Mesures** : θ après G générations, évaluations pour retrouver la qualité de la loi d'origine, θ de l'ancienne loi
- **Origine** : k : 2 → 4 ; stratégies froid / population stockée / CBL ; 8 configurations ; 30 runs
- **Profil** : complet · durée 763.9 s · 2026-12-12T13:15:42
- **Verdict** : OK

**Résultat clé** : plus rapide jusqu'à la cible : GP-MC (cas), 245 évaluations contre 2928 pour GP à froid (+92 %)

Procédé k : 2 → 4. Ancienne loi sur le nouveau procédé : θ médian 0.2894. Budget égal de 3000 évaluations, 30 runs appariés. Cible = θ final médian de GP à froid (0.1754). θ précoce = après 750 évaluations. p = Wilcoxon apparié du θ final contre GP à froid.

| Configuration (démarrage) | θ précoce | θ final | p | Cible atteinte | Évaluations jusqu'à la cible |
|---|---|---|---|---|---|
| GP (froid) | 0.2148 | 0.1754 | — | 15/30 | 2928 |
| GP (population) | 0.1819 | 0.1719 | 0.00585 | 25/30 | 2000 |
| GP-C (cas) | 0.1754 | 0.1697 | 5.48e-06 | 30/30 | 762 |
| GP-M (froid) | 0.2147 | 0.1722 | 0.195 | 23/30 | 2000 |
| GP-M (population) | 0.1831 | 0.1742 | 0.524 | 18/30 | 2638 |
| GP-MC (cas) | 0.1722 | 0.1704 | 8.88e-06 | 30/30 | 245 |
| GP-R (froid) | 0.1913 | 0.1731 | 0.225 | 21/30 | 2360 |
| GP-R (population) | 0.1834 | 0.1740 | 0.565 | 20/30 | 2112 |
| GP-CR (cas) | 0.1731 | 0.1689 | 4.5e-06 | 30/30 | 470 |
| GP-MR (froid) | 0.2101 | 0.1825 | 0.00349 | 6/30 | > budget |
| GP-MR (population) | 0.1825 | 0.1770 | 0.118 | 13/30 | > budget |
| GP-MCR (cas) | 0.1725 | 0.1701 | 5.48e-06 | 30/30 | 425 |

## Graphiques

![graphique.png](D-01/graphique.png)

## D-02 — Proximité des cas et transfert négatif

- **Domaine / cas** : Ré-optimisation en ligne / ré-optimisation
- **But** : Mesurer comment l'intérêt de C dépend de la distance entre le nouveau procédé et les cas de la base, et détecter un éventuel transfert négatif (cas éloignés qui ralentissent la recherche).
- **Mesures** : θ final et évaluations jusqu'à la cible selon la distance du cas le plus proche
- **Origine** : procédés cibles à distance croissante de la base (×1,1 à ×3 sur k) ; GP contre GP-C
- **Profil** : complet · durée 474.5 s · 2026-12-19T13:17:40
- **Verdict** : OK

**Résultat clé** : transfert négatif significatif : aucun ; C n'apporte plus rien à partir de k × 1.1

Procédé cible k = 2 × f ; base de cas A-03 seule (sans l'historique du plant). Budget égal de 3000 évaluations, 30 runs. Rapport = θ final médian GP-C / GP. Transfert négatif = rapport > 1 avec p < 0,05.

| Procédé cible | Distance du cas le plus proche | θ GP | θ GP-C | Rapport | p | Év. jusqu'à la cible GP | Év. GP-C |
|---|---|---|---|---|---|---|---|
| k × 1.1 | 0.106 | 0.0916 | 0.0931 | 1.017 | 0.951 | 2973 | 3001 |
| k × 1.5 | 0.158 | 0.1227 | 0.1235 | 1.007 | 0.565 | 2928 | 3001 |
| k × 2.0 | 0.248 | 0.1754 | 0.1697 | 0.968 | 5.48e-06 | 2928 | 762 |
| k × 3.0 | 0.450 | 0.2887 | 0.2869 | 0.994 | 3.26e-05 | 2928 | 1145 |

## Graphiques

![graphique.png](D-02/graphique.png)

## D-03 — Taille de la base de cas

- **Domaine / cas** : Ré-optimisation en ligne / ré-optimisation
- **But** : Mesurer le gain de C selon le nombre de cas disponibles (base qui se remplit au fil de l'exploitation).
- **Mesures** : θ final et évaluations jusqu'à la cible pour 0, 1, 3, 5, 10, 20 cas
- **Origine** : sous-bases de A-03 ; GP-C
- **Profil** : complet · durée 348.8 s · 2026-12-12T13:29:21
- **Verdict** : OK

**Résultat clé** : θ final médian : 0 cas 0.1754 → 20 cas 0.1697 ; évaluations jusqu'à la cible 2928 → 762

Procédé k = 4 ; sous-bases tirées de A-03 (ordre aléatoire fixe) ; 0 cas = GP à froid. Cible = θ final médian à 0 cas (0.1754).

| Cas dans la base | Distance du plus proche | θ final médian | Évaluations jusqu'à la cible |
|---|---|---|---|
| 0 | — | 0.1754 | 2928 |
| 1 | 0.478 | 0.1707 | 1415 |
| 3 | 0.308 | 0.1705 | 1280 |
| 5 | 0.248 | 0.1723 | 1955 |
| 10 | 0.248 | 0.1735 | 2180 |
| 20 | 0.248 | 0.1697 | 762 |

## Graphiques

![graphique.png](D-03/graphique.png)

## D-04 — Cycle complet en ligne : déclenchement, ré-optimisation, remplacement

- **Domaine / cas** : Ré-optimisation en ligne / ré-optimisation
- **But** : Évaluer de bout en bout le mécanisme de l'article par variante : détection de la dégradation (seuil sur l'erreur de suivi), ré-optimisation sur la CVM (durée = évaluations × 0,0125 s), règle de remplacement (nouvelle loi déployée seulement si meilleure et stable sur un horizon long).
- **Mesures** : temps de détection, temps jusqu'au déploiement, erreur de suivi supplémentaire, lois rejetées
- **Origine** : changement k : 2 → 4 à t = 0 ; 8 configurations × 30 runs
- **Profil** : complet · durée 234.5 s · 2026-12-19T13:21:35
- **Verdict** : OK

**Résultat clé** : erreur de suivi cumulée médiane : GP 31.22, meilleure GP-CR 28.19 ; nouvelle loi acceptée GP 29/30

Exploitation continue (consigne alternant 1 / 0 toutes les 10 s). À t = 0, k : 2 → 4. Déclenchement (éq. trigger) : coût fenêtré sur W = 200 pas > (1 + 0.2) × coût fenêtré au déploiement. Ré-optimisation : variantes sans C depuis la population stockée (article), variantes avec C depuis la base de cas (A-03 + historique du plant) ; durée = évaluations × 0.0125 s. Remplacement si θ nouvelle < θ ancienne et loi stable sur 200 s. IAE total sur un horizon commun aux configurations d'un même run ; p = Wilcoxon apparié contre GP.

| Configuration | Détection (s) | Optimisation (s) | Déploiement (s) | Nouvelle loi acceptée | IAE total médian | p |
|---|---|---|---|---|---|---|
| GP (population) | 10.0 | 10.4 | 20.4 | 29/30 | 31.22 | — |
| GP-M (population) | 10.0 | 13.0 | 23.0 | 30/30 | 31.96 | 0.422 |
| GP-R (population) | 10.0 | 10.1 | 20.4 | 29/30 | 30.94 | 0.247 |
| GP-C (cas) | 10.0 | 13.5 | 23.5 | 30/30 | 30.83 | 0.217 |
| GP-MR (population) | 10.0 | 12.5 | 22.5 | 30/30 | 32.45 | 0.355 |
| GP-MC (cas) | 10.0 | 9.2 | 19.2 | 30/30 | 30.23 | 0.376 |
| GP-CR (cas) | 10.0 | 12.1 | 22.1 | 30/30 | 28.19 | 0.00107 |
| GP-MCR (cas) | 10.0 | 14.6 | 24.6 | 30/30 | 28.93 | 0.168 |

## Graphiques

![graphique.png](D-04/graphique.png)

## D-05 — Sensibilité du déclencheur de la ré-optimisation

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

![graphique.png](D-05/graphique.png)

## E-01 — Exactitude de la reprise par variante

- **Domaine / cas** : Compatibilité avec le checkpointing / validation
- **But** : Prouver qu'après rollbacks et redémarrages, sous pannes fréquentes (η = 0,2 s⁻¹), chaque variante retrouve exactement la loi et le θ de l'exécution sans panne (état du bandit RL et de la DE compris), avec des restaurations fiables (p = 1) puis non fiables (p = 0,5).
- **Mesures** : loi et θ identiques, évaluations utiles identiques
- **Origine** : 8 configurations × 10 graines × p ∈ {1 ; 0,5}
- **Profil** : complet · durée 2941.3 s · 2026-12-19T14:11:02
- **Verdict** : OK

**Résultat clé** : reprise exacte : 160/160 runs (loi, θ et évaluations identiques)

Pannes fréquentes (η = 0,2 s⁻¹), intervalle de Young, restaurations fiables (p = 1) puis non fiables (p = 0,5). Référence : même graine sans panne. L'état sauvegardé contient la population, les coûts, le générateur aléatoire et, pour les variantes, la table Q et le journal du bandit (R) et les compteurs de la DE (M).

| Configuration | Runs identiques | Pannes / run | Rollbacks / run | Redémarrages / run |
|---|---|---|---|---|
| GP | 20/20 | 14.2 | 6.2 | 8.1 |
| GP-M | 20/20 | 141.6 | 54.2 | 87.3 |
| GP-R | 20/20 | 3.6 | 1.9 | 1.8 |
| GP-C | 20/20 | 4.2 | 2.4 | 1.8 |
| GP-MR | 20/20 | 22.4 | 9.8 | 12.7 |
| GP-MC | 20/20 | 11.8 | 6.0 | 5.8 |
| GP-CR | 20/20 | 9.7 | 5.0 | 4.8 |
| GP-MCR | 20/20 | 55.8 | 23.9 | 31.9 |


## E-02 — Taille et coût de l'état sauvegardé

- **Domaine / cas** : Compatibilité avec le checkpointing / mesure
- **But** : Mesurer ce que chaque variante ajoute à l'état GP sauvegardé en SVM (table Q du bandit, journal des actions) et les temps réels de sérialisation, sauvegarde et restauration.
- **Mesures** : taille (Ko), sérialisation, sauvegarde, restauration (ms), durée simulée d'une génération
- **Origine** : 8 configurations ; état après 1, 10 et 50 générations
- **Profil** : complet · durée 22.8 s · 2026-12-19T14:11:24
- **Verdict** : OK

**Résultat clé** : état GP 16 Ko ; ajout des variantes au plus 0.8 Ko (GP-MCR) ; restauration ≤ 16 ms

État sérialisé en JSON comme en SVM, écrit sur disque (fsync) puis relu et restauré dans un moteur neuf ; mesures sur cette machine. Écart = taille totale par rapport à GP (la population diffère d'une variante à l'autre) ; « part variante » = ce que la variante ajoute à l'état.

| Configuration | Génération | État (Ko) | Part variante (Ko) | Écart vs GP | Sérialisation (ms) | Sauvegarde (ms) | Restauration (ms) | Génération simulée (s) |
|---|---|---|---|---|---|---|---|---|
| GP | 10 | 16.3 | 0.00 | +0.0 % | 1.4 | 14.9 | 12.3 | 0.56 |
| GP-M | 43 | 25.6 | 0.75 | +57.4 % | 2.1 | 14.9 | 11.9 | 0.56 |
| GP-R | 9 | 14.3 | 0.32 | -12.0 % | 1.1 | 21.9 | 11.6 | 0.56 |
| GP-C | 8 | 17.3 | 0.29 | +6.2 % | 1.5 | 13.5 | 13.7 | 0.56 |
| GP-MR | 24 | 18.8 | 0.61 | +15.4 % | 1.4 | 20.1 | 11.6 | 0.56 |
| GP-MC | 7 | 17.6 | 0.32 | +8.2 % | 1.5 | 17.7 | 16.1 | 0.56 |
| GP-CR | 8 | 17.7 | 0.30 | +8.6 % | 2.0 | 18.1 | 15.0 | 0.56 |
| GP-MCR | 34 | 23.1 | 0.76 | +42.0 % | 1.7 | 17.9 | 15.2 | 1.50 |

## Graphiques

![graphique.png](E-02/graphique.png)

## E-03 — Gain du checkpoint sous pannes par variante

- **Domaine / cas** : Compatibilité avec le checkpointing / pannes
- **But** : Vérifier que le bénéfice principal de l'article (temps CVM et évaluations recalculées réduits) est conservé pour chaque variante, avec une durée d'unité proportionnelle aux évaluations réellement faites.
- **Mesures** : temps CVM, évaluations recalculées, gains appariés sans checkpoint / Young / une sauvegarde par génération
- **Origine** : η = 0,05 ; φc = 0,5 ; p = 0,9 ; 8 configurations × 100 runs appariés
- **Profil** : complet · durée 3115.1 s · 2026-12-12T15:15:31
- **Verdict** : OK

**Résultat clé** : gain de temps CVM (Young) : GP 21.5 ± 20.5 % ; significatif pour 8/8 configurations

η = 0,05 s⁻¹, φc = 0,5 s, p = 0,9, ε = 0,5 s, δ = 2 s ; 100 runs appariés par configuration. Gain = réduction appariée du temps CVM par rapport à « sans checkpoint ». Loi identique = même loi pour les trois stratégies.

| Configuration | Stratégie | Temps CVM (s) | 99ᵉ centile (s) | Éval. recalculées | Gain | Loi identique |
|---|---|---|---|---|---|---|
| GP | sans checkpoint | 20.67 ± 5.48 | 123.8 | 609 ± 325 | — | 100/100 |
| GP | Young | 16.22 ± 2.34 | 70.9 | 237 ± 92 | 21.5 ± 20.5 % |  |
| GP | une sauvegarde par génération | 24.42 ± 3.02 | 71.4 | 146 ± 59 | -18.1 ± 20.8 % |  |
| GP-M | sans checkpoint | 47.72 ± 13.17 | 344.7 | 2070 ± 868 | — | 100/100 |
| GP-M | Young | 26.60 ± 4.06 | 87.6 | 423 ± 177 | 44.2 ± 23.5 % |  |
| GP-M | une sauvegarde par génération | 38.49 ± 6.22 | 148.4 | 505 ± 215 | 19.3 ± 23.8 % |  |
| GP-R | sans checkpoint | 19.48 ± 3.93 | 88.6 | 506 ± 203 | — | 100/100 |
| GP-R | Young | 16.02 ± 2.20 | 56.7 | 198 ± 69 | 17.8 ± 12.8 % |  |
| GP-R | une sauvegarde par génération | 24.00 ± 3.02 | 76.7 | 106 ± 44 | -23.2 ± 11.0 % |  |
| GP-C | sans checkpoint | 14.68 ± 2.45 | 63.9 | 322 ± 133 | — | 100/100 |
| GP-C | Young | 12.96 ± 1.31 | 30.8 | 151 ± 50 | 11.7 ± 11.5 % |  |
| GP-C | une sauvegarde par génération | 19.59 ± 1.79 | 42.2 | 87 ± 30 | -33.4 ± 11.4 % |  |
| GP-MR | sans checkpoint | 29.53 ± 8.46 | 219.6 | 1076 ± 529 | — | 100/100 |
| GP-MR | Young | 20.19 ± 3.97 | 59.6 | 320 ± 161 | 31.6 ± 23.4 % |  |
| GP-MR | une sauvegarde par génération | 26.32 ± 4.39 | 74.1 | 208 ± 108 | 10.9 ± 23.0 % |  |
| GP-MC | sans checkpoint | 41.96 ± 17.33 | 213.5 | 1772 ± 1233 | — | 100/100 |
| GP-MC | Young | 24.49 ± 2.98 | 65.3 | 374 ± 114 | 41.6 ± 36.7 % |  |
| GP-MC | une sauvegarde par génération | 31.33 ± 4.03 | 120.7 | 317 ± 131 | 25.3 ± 36.3 % |  |
| GP-CR | sans checkpoint | 23.22 ± 4.37 | 89.7 | 701 ± 240 | — | 100/100 |
| GP-CR | Young | 17.33 ± 1.89 | 39.6 | 214 ± 58 | 25.4 ± 13.8 % |  |
| GP-CR | une sauvegarde par génération | 25.99 ± 3.12 | 57.4 | 113 ± 45 | -12.0 ± 12.3 % |  |
| GP-MCR | sans checkpoint | 88.69 ± 36.79 | 745.0 | 4891 ± 2653 | — | 100/100 |
| GP-MCR | Young | 33.94 ± 5.17 | 104.9 | 705 ± 235 | 61.7 ± 38.8 % |  |
| GP-MCR | une sauvegarde par génération | 40.03 ± 4.98 | 112.4 | 480 ± 157 | 54.9 ± 38.7 % |  |

## Graphiques

![graphique.png](E-03/graphique.png)

## E-04 — Ré-optimisation sous pannes

- **Domaine / cas** : Compatibilité avec le checkpointing / pannes
- **But** : Combiner D et E : la ré-optimisation après un changement du procédé s'exécute sur une CVM qui tombe en panne ; temps jusqu'au déploiement par variante, avec et sans checkpoint.
- **Mesures** : temps jusqu'au déploiement, pannes, évaluations recalculées, gains appariés
- **Origine** : k : 2 → 4 ; η = 0,05 ; stratégies sans checkpoint / Young ; 8 configurations
- **Profil** : complet · durée 780.1 s · 2026-12-19T14:24:26
- **Verdict** : OK

**Résultat clé** : ré-optimisation sous pannes avec checkpoint : GP 14.9 s (médiane) ; plus rapides : GP-R, GP-MC

Cycle de D-04 (k : 2 → 4) exécuté sur une CVM en panne (η = 0,05 s⁻¹), sans checkpoint et avec l'intervalle de Young ; 30 runs appariés. Temps = durée de la ré-optimisation (temps CVM simulé, sauvegardes et reprises comprises).

| Configuration | Sans checkpoint (s) | Young (s) | Gain | 99ᵉ centile (s) |
|---|---|---|---|---|
| GP | 16.67 ± 3.82 | 15.46 ± 2.91 | 7.2 ± 13.1 % | 52.4 / 36.2 |
| GP-M | 37.07 ± 16.46 | 21.60 ± 4.62 | 41.7 ± 34.3 % | 231.7 / 59.5 |
| GP-R | 22.77 ± 14.19 | 16.62 ± 4.00 | 27.0 ± 50.3 % | 226.2 / 51.7 |
| GP-C | 35.47 ± 16.05 | 21.46 ± 4.10 | 39.5 ± 39.0 % | 210.9 / 44.8 |
| GP-MR | 28.98 ± 11.34 | 20.86 ± 6.21 | 28.0 ± 23.8 % | 122.2 / 92.2 |
| GP-MC | 44.43 ± 38.72 | 19.62 ± 5.22 | 55.8 ± 77.6 % | 502.8 / 63.9 |
| GP-CR | 23.02 ± 6.10 | 19.91 ± 4.15 | 13.5 ± 15.4 % | 86.4 / 57.0 |
| GP-MCR | 43.08 ± 19.88 | 27.02 ± 7.38 | 37.3 ± 38.6 % | 276.9 / 114.3 |

## Graphiques

![graphique.png](E-04/graphique.png)

## F-01 — Coût de calcul des variantes

- **Domaine / cas** : Coût, comparaison statistique et choix / mesure
- **But** : Chiffrer le prix des enrichissements : évaluations, temps réel et temps CVM simulé par run, part des évaluations consommées par la DE, surcoût relatif à GP.
- **Mesures** : évaluations, temps réel (s), temps CVM simulé (s), part DE (%), surcoût (%)
- **Origine** : réanalyse de B-01
- **Profil** : complet · durée 0.0 s · 2026-12-12T15:29:22
- **Verdict** : OK

**Résultat clé** : coût médian GP 785 évaluations (9.8 s CVM) ; au-delà de ×2 : GP-MCR

Réanalyse de B-01 (médianes). Temps CVM simulé = évaluations × 0.0125 s (25 MI sur 2 000 MIPS) ; temps réel mesuré sur cette machine.

| Configuration | Évaluations | Rapport à GP | Temps CVM (s) | Temps réel (s) | Part DE | Générations |
|---|---|---|---|---|---|---|
| GP | 785 | ×1.00 | 9.8 | 4.95 | 0 % | 16 |
| GP-M | 1265 | ×1.61 | 15.8 | 8.42 | 32 % | 18 |
| GP-R | 740 | ×0.94 | 9.2 | 4.63 | 0 % | 15 |
| GP-C | 762 | ×0.97 | 9.5 | 5.23 | 0 % | 16 |
| GP-MR | 785 | ×1.00 | 9.8 | 4.77 | 40 % | 14 |
| GP-MC | 1130 | ×1.44 | 14.1 | 7.77 | 42 % | 13 |
| GP-CR | 852 | ×1.09 | 10.7 | 5.98 | 0 % | 18 |
| GP-MCR | 1812 | ×2.31 | 22.7 | 11.22 | 34 % | 18 |

## Graphiques

![graphique.png](F-01/graphique.png)

## F-02 — Comparaison statistique avec GP

- **Domaine / cas** : Coût, comparaison statistique et choix / décision
- **But** : Décider sans ambiguïté si chaque variante est meilleure, équivalente ou moins bonne que GP : tests de Wilcoxon appariés par graine (correction de Holm) et taille d'effet (δ de Cliff) sur les critères clés.
- **Mesures** : p ajustés, δ de Cliff, verdict par critère (θ nominal, θ à budget égal, IAE sous bruit, ré-optimisation)
- **Origine** : B-01, B-02, C-01, D-04
- **Profil** : complet · durée 0.1 s · 2026-12-12T15:29:22
- **Verdict** : OK

**Résultat clé** : critères où la variante bat GP (Holm, α = 0.05) : GP-M 0/4, GP-R 0/4, GP-C 2/4, GP-MR 0/4, GP-MC 2/4, GP-CR 4/4, GP-MCR 2/4

Wilcoxon apparié bilatéral (par graine ou par run) de chaque variante contre GP, correction de Holm sur les 28 comparaisons, δ de Cliff (> 0 : la variante a plus souvent la plus petite valeur ; |δ| ≥ 0,33 effet moyen, ≥ 0,47 grand). Tous les critères sont des coûts (plus bas = meilleur).

| Configuration | θ nominal | θ à budget égal | IAE sous bruit 0,1 | Ré-optimisation (IAE total) |
|---|---|---|---|---|
| GP-M | équivalente (p = 1, δ = +0.28) | équivalente (p = 1, δ = -0.13) | équivalente (p = 1, δ = +0.06) | équivalente (p = 1, δ = -0.07) |
| GP-R | équivalente (p = 1, δ = -0.03) | équivalente (p = 1, δ = +0.20) | équivalente (p = 1, δ = -0.05) | équivalente (p = 1, δ = +0.05) |
| GP-C | meilleure (p = 9e-05, δ = +0.72) | meilleure (p = 0.0037, δ = +0.55) | équivalente (p = 0.4, δ = +0.32) | équivalente (p = 1, δ = +0.11) |
| GP-MR | équivalente (p = 1, δ = -0.17) | moins bonne (p = 0.00038, δ = -0.61) | équivalente (p = 1, δ = -0.17) | équivalente (p = 1, δ = -0.04) |
| GP-MC | meilleure (p = 9e-05, δ = +0.93) | équivalente (p = 0.8, δ = +0.33) | meilleure (p = 0.0033, δ = +0.68) | équivalente (p = 1, δ = +0.02) |
| GP-CR | meilleure (p = 0.00018, δ = +0.84) | meilleure (p = 0.037, δ = +0.59) | meilleure (p = 0.022, δ = +0.46) | meilleure (p = 0.021, δ = +0.32) |
| GP-MCR | meilleure (p = 6.9e-05, δ = +0.92) | équivalente (p = 0.4, δ = +0.44) | meilleure (p = 0.018, δ = +0.55) | équivalente (p = 1, δ = +0.16) |

## Graphiques

![graphique.png](F-02/graphique.png)

## F-03 — Synthèse multicritère et choix de la solution

- **Domaine / cas** : Coût, comparaison statistique et choix / décision
- **But** : Choisir la solution à retenir : score multicritère pondéré (qualité, fiabilité, robustesse, ré-optimisation, coût) sous contraintes éliminatoires (reprise exacte E-01, stabilité C-05, surcoût F-01).
- **Mesures** : score par critère et global, classement, solution retenue et justification
- **Origine** : poids : qualité 0,30 ; ré-optimisation 0,25 ; fiabilité 0,15 ; robustesse 0,15 ; coût 0,15
- **Profil** : complet · durée 0.0 s · 2026-12-12T15:29:23
- **Verdict** : DÉCISION

**Résultat clé** : solution retenue : GP-CR — GP-CR obtient le meilleur score parmi les variantes admissibles (0.97).

Score de chaque critère normalisé entre 0 (moins bonne configuration) et 1 (meilleure), puis pondéré : qualité 0.30, ré-optimisation 0.25, fiabilité 0.15, robustesse 0.15, coût 0.15. Admissible : reprise exacte (E-01), part de lois stables au moins celle de GP − 5 points (C-05), coût ≤ ×2 GP (F-01), pas moins robuste au bruit et au moins un gain significatif (F-02). La solution retenue est la variante admissible de meilleur score, GP standard sinon.

| Configuration | qualité | ré-optimisation | fiabilité | robustesse | coût | Score | Admissible / motif |
|---|---|---|---|---|---|---|---|
| GP-CR | 1.00 | 1.00 | 0.96 | 0.93 | 0.90 | 0.968 | admissible |
| GP-C | 0.92 | 0.38 | 0.91 | 1.00 | 0.98 | 0.806 | admissible |
| GP-MC | 0.85 | 0.52 | 1.00 | 0.88 | 0.64 | 0.763 | admissible |
| GP-MCR | 0.87 | 0.83 | 1.00 | 0.76 | 0.00 | 0.733 | coût > ×2 (F-01) |
| GP | 0.49 | 0.29 | 0.72 | 0.97 | 0.96 | 0.616 | admissible |
| GP-R | 0.56 | 0.36 | 0.59 | 0.79 | 1.00 | 0.613 | aucun gain significatif (F-02) |
| GP-M | 0.63 | 0.12 | 0.76 | 0.86 | 0.51 | 0.536 | aucun gain significatif (F-02) |
| GP-MR | 0.00 | 0.00 | 0.00 | 0.00 | 0.96 | 0.144 | moins de lois stables (C-05); aucun gain significatif (F-02) |

**Décision** : GP-CR obtient le meilleur score parmi les variantes admissibles (0.97).

## Graphiques

![graphique.png](F-03/graphique.png)
