# Plan de tests d'EdgeControl

68 tests en deux parties. Partie I : les 41 tests de la campagne de l'article (section 5), conservés sans modification. Partie II : 27 tests « GP et ses variantes » — GP standard est conservé sans modification ; les variantes M (métaheuristique DE), R (apprentissage par renforcement) et C (base de cas) sont évaluées seules et combinées, et la solution est choisie à la fin (F-03).

## Questions de recherche

- **QA** — Les résultats de l'article (section 5 : génération des lois, checkpointing, GP + checkpointing, tables de l'article) sont-ils reproduits par le simulateur actuel, qui contient les variantes ? → GP-01, GP-02, GP-03, GP-04, GP-05, GP-06, GP-07, GP-08, GP-09, GP-10, CK-01, CK-02, CK-03, CK-04, CK-05, CK-06, CK-07, CK-08, CK-09, CK-10, CK-11, GC-01, GC-02, GC-03, GC-04, GC-05, GC-06, GC-07, GC-08, GC-09, GC-10, GC-11, AR-01, AR-02, AR-03, AR-04, AR-05, AR-06, AR-07, AR-08, AR-09
- **Q0** — Le GP de l'article, conservé sans modification, est-il reproduit et constitue-t-il une référence fiable ? → A-01, A-02
- **Q1** — Une variante produit-elle de meilleures lois que GP, à configuration égale et à budget d'évaluations égal ? → B-01, B-02, B-04, B-05, C-06
- **Q2** — Une variante rend-elle la recherche plus fiable : moins de dispersion entre exécutions, de stagnation et de croissance inutile des arbres (bloat) ? → B-03, B-06
- **Q3** — Les lois produites par les variantes restent-elles au moins aussi robustes que celles de GP ? → C-01, C-02, C-03, C-04, C-05
- **Q4** — Une variante accélère-t-elle la ré-optimisation en ligne de la loi après un changement du procédé ? → A-03, D-01, D-02, D-03, D-04, D-05
- **Q5** — Les variantes restent-elles compatibles avec le checkpointing : reprise exacte, état sauvegardé, gain ? → E-01, E-02, E-03, E-04
- **Q6** — À quel coût de calcul, et quelle solution retenir ? → F-01, F-02, F-03

## Hypothèses

- **H-M** — La DE sur les constantes (M) abaisse θ, au prix d'évaluations supplémentaires (limite L2). → B-01, B-02, B-04, B-05, C-06, D-01, D-04, F-02
- **H-R** — Le choix des opérateurs par RL (R) réduit la stagnation et la dispersion à budget égal (L1, L3). → B-01, B-02, B-03, B-04, B-05, C-06, D-01, D-04, F-02
- **H-C** — L'initialisation à base de cas (C) réduit le démarrage à froid quand des cas proches existent, sans transfert négatif quand ils sont éloignés (L5). → A-03, B-01, B-02, B-03, B-04, B-05, D-01, D-02, D-03, D-04, E-04, F-02
- **H-X** — Les enrichissements sont complémentaires : une combinaison fait au moins aussi bien que le meilleur seul. → B-01, D-04, F-02, F-03
- **H-K** — Toutes les variantes gardent une reprise exacte et le gain du checkpointing de l'article. → E-01, E-02, E-03, E-04

## Limites connues de GP visées

- **L1** — convergence prématurée et stagnation de la population → B-01, B-02, B-03
- **L2** — réglage imprécis des constantes numériques (GP les modifie par mutations aveugles) → B-01
- **L3** — forte variabilité entre exécutions (initialisation et opérateurs aléatoires) → B-03
- **L4** — croissance des arbres sans gain de qualité (bloat) → B-06
- **L5** — démarrage à froid et coût des évaluations de θ (simulation du procédé) → A-03, B-02, B-05, D-01, D-02, D-03, F-01

# Partie I — campagne de l'article

## GP — Article — GP (génération des lois) (10 tests)

### GP-01 — Génération et performance nominale des lois

- **But** : Vérifier que GP produit, pour chaque graine, une loi exécutable, et situer sa qualité (précision, effort) face au PID de référence et au PID optimisé par évolution différentielle (PID-DE), sur 30 graines.
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : article (Tables 3-4), étendu à 30 graines
- **Mesures** : θ, IAE, ISE, dépassement, temps de réponse, erreur finale, énergie ∫σ², |σ| max, chatter ; loi médiane
- **Critère** : valeurs cohérentes avec la section 5 de l'article (mêmes graines et paramètres)
- **Dépend de** : — · ancien identifiant : GP-N1
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### GP-02 — Convergence et budget de recherche

- **But** : Comprendre la dispersion des lois GP : courbe de convergence de θ par génération, nombre de générations réellement effectuées et raison d'arrêt (stagnation, cible, budget).
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : nouveau
- **Mesures** : θ(génération) moyen ± IC95, générations effectuées, raisons d'arrêt
- **Critère** : valeurs cohérentes avec la section 5 de l'article (mêmes graines et paramètres)
- **Dépend de** : GP-01 · ancien identifiant : GP-N2
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### GP-03 — Variantes de GP

- **But** : Mesurer l'effet de la configuration de GP (sélection par roulette ou tournoi, feuilles ∫e et de/dt) pour savoir si les limites observées viennent de GP ou de sa configuration.
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : nouveau
- **Mesures** : θ, erreur finale, IAE, énergie
- **Critère** : valeurs cohérentes avec la section 5 de l'article (mêmes graines et paramètres)
- **Dépend de** : — · ancien identifiant : GP-N5
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### GP-04 — Robustesse au bruit de mesure

- **But** : Mesurer la sensibilité de chaque loi à un bruit de mesure croissant, en particulier l'agitation de la commande (usure des actionneurs), argument principal en faveur de GP.
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : article (Table 6), étendu
- **Mesures** : IAE, énergie, chatter, erreur finale pour un bruit de 0 ; 0,02 ; 0,05 ; 0,1
- **Critère** : valeurs cohérentes avec la section 5 de l'article (mêmes graines et paramètres)
- **Dépend de** : GP-01 · ancien identifiant : GP-N3
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### GP-05 — Rejet de perturbation

- **But** : Mesurer la capacité de chaque loi à revenir à la consigne après un choc sur la position en régime établi (point faible attendu d'une loi sans action intégrale).
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : article (Table 5), étendu
- **Mesures** : temps de retour dans la bande des 5 %, écart maximal, IAE après le choc (chocs 0,2 ; 0,5 ; 1)
- **Critère** : valeurs cohérentes avec la section 5 de l'article (mêmes graines et paramètres)
- **Dépend de** : GP-01 · ancien identifiant : GP-N4
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### GP-06 — Comparaison équitable GP / PID

- **But** : Rendre la comparaison défendable : saturer les PID dans la plage de la loi GP, filtrer leur dérivée, et initialiser GP avec la loi PID-DE pour voir si GP peut l'améliorer.
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : nouveau
- **Mesures** : θ, IAE, dépassement, erreur finale, énergie ; chatter et énergie sous bruit 0,1
- **Critère** : valeurs cohérentes avec la section 5 de l'article (mêmes graines et paramètres)
- **Dépend de** : GP-01 · ancien identifiant : GP-N6
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### GP-07 — Sensibilité aux variations du procédé

- **But** : Mesurer la dégradation d'une loi apprise sur le procédé nominal quand le procédé change (masse, raideur, amortissement), pour justifier la ré-optimisation de la loi par GP (testée en GC-11).
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : nouveau
- **Mesures** : θ, IAE, erreur finale, divergences selon m, k et c
- **Critère** : valeurs cohérentes avec la section 5 de l'article (mêmes graines et paramètres)
- **Dépend de** : GP-01
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### GP-08 — Effet du retard réseau de l'edge

- **But** : Mesurer la tolérance de chaque loi au retard aller-retour entre le plant et le serveur edge (0 à 400 ms), qui s'ajoute à la boucle de commande à distance.
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : nouveau
- **Mesures** : θ, IAE, dépassement, chatter, divergences selon le retard
- **Critère** : valeurs cohérentes avec la section 5 de l'article (mêmes graines et paramètres)
- **Dépend de** : GP-01
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### GP-09 — Généralité sur d'autres procédés

- **But** : Vérifier que les constats faits sur le bras robotisé valent pour d'autres procédés : moteur à courant continu, procédé instable, réservoir non linéaire (GP contre PID-DE).
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : nouveau
- **Mesures** : θ, IAE, dépassement, erreur finale, énergie, chatter sous bruit 0,05, divergences
- **Critère** : valeurs cohérentes avec la section 5 de l'article (mêmes graines et paramètres)
- **Dépend de** : — · ancien identifiant : GP-N7
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### GP-10 — Panne de CVM pendant l'exploitation de la loi

- **But** : Mesurer ce que devient le plant quand la CVM qui applique la loi tombe (le checkpoint protège le calcul, pas la commande) : transitoire ou régime établi, actionneur qui maintient σ ou passe à σ = 0.
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : nouveau
- **Mesures** : dérive pendant la panne, temps de récupération, IAE après la panne, divergences
- **Critère** : valeurs cohérentes avec la section 5 de l'article (mêmes graines et paramètres)
- **Dépend de** : GP-01 · ancien identifiant : GP-F1
- **Sorties** : data.csv, summary.json, summary.md, graphiques

## CK — Article — checkpointing (tâche générique) (11 tests)

### CK-01 — Coût du checkpointing sans panne

- **But** : Chiffrer le prix des sauvegardes quand aucune panne ne survient, selon l'intervalle et le coût de sauvegarde φc.
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : nouveau
- **Mesures** : temps total, nombre de checkpoints, surcoût (%)
- **Critère** : mesures dans l'IC95 du modèle analytique Ĥ(K) ; valeurs cohérentes avec la section 5
- **Dépend de** : — · ancien identifiant : CK-N1
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### CK-02 — Configuration de référence et intervalle optimal

- **But** : Établir le gain du checkpoint dans la configuration de l'article (Young, φ/K*, sans checkpoint) et vérifier que l'intervalle de Young est proche de l'optimum simulé.
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : article (Table 7, Fig. 14)
- **Mesures** : temps moyen ± IC95, gain apparié, travail perdu, sauvegardes, reprises ; balayage de l'intervalle
- **Critère** : mesures dans l'IC95 du modèle analytique Ĥ(K) ; valeurs cohérentes avec la section 5
- **Dépend de** : — · ancien identifiant : CK-F1
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### CK-03 — Sensibilité au taux de panne η

- **But** : Situer à partir de quelle fréquence de pannes le checkpoint devient utile (η de 0 à 0,2 s⁻¹).
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : article (Table 8), étendu
- **Mesures** : temps moyen, gain, H(K*)
- **Critère** : mesures dans l'IC95 du modèle analytique Ĥ(K) ; valeurs cohérentes avec la section 5
- **Dépend de** : — · ancien identifiant : CK-F2
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### CK-04 — Sensibilité au coût de sauvegarde φc

- **But** : Trouver le coût de sauvegarde au-delà duquel le checkpoint est perdant et vérifier que le modèle, avec l'option « sans checkpoint », le détecte.
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : article (Tables 9 et 11)
- **Mesures** : temps moyen, gain, stratégie conseillée par le modèle
- **Critère** : mesures dans l'IC95 du modèle analytique Ĥ(K) ; valeurs cohérentes avec la section 5
- **Dépend de** : — · ancien identifiant : CK-F3
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### CK-05 — Restaurations échouées (p)

- **But** : Mesurer l'effet d'un checkpoint corrompu ou d'une SVM indisponible : à partir de quelle fiabilité de restauration le checkpoint est rentable.
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : article (Table 10), étendu
- **Mesures** : temps moyen, restaurations échouées, redémarrages, écart au modèle
- **Critère** : mesures dans l'IC95 du modèle analytique Ĥ(K) ; valeurs cohérentes avec la section 5
- **Dépend de** : — · ancien identifiant : CK-F4
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### CK-06 — Coûts de reprise ε et δ

- **But** : Vérifier que le gain ne dépend pas d'un choix arbitraire des durées de rollback ε et de redémarrage δ.
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : nouveau
- **Mesures** : temps moyen avec et sans checkpoint, gain
- **Critère** : mesures dans l'IC95 du modèle analytique Ĥ(K) ; valeurs cohérentes avec la section 5
- **Dépend de** : — · ancien identifiant : CK-F5
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### CK-07 — Pannes pendant la sauvegarde

- **But** : Mesurer la part des sauvegardes perdues quand la CVM tombe pendant l'écriture du checkpoint.
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : nouveau
- **Mesures** : sauvegardes interrompues par run, part des sauvegardes perdues, temps moyen
- **Critère** : mesures dans l'IC95 du modèle analytique Ĥ(K) ; valeurs cohérentes avec la section 5
- **Dépend de** : — · ancien identifiant : CK-F6
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### CK-08 — Pannes non exponentielles (Weibull)

- **But** : Vérifier que le checkpoint reste rentable quand les pannes ne suivent pas la loi exponentielle supposée par Young (pannes groupées ou d'usure, même MTBF).
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : nouveau
- **Mesures** : temps moyen et gain pour une forme k de 0,5 à 3
- **Critère** : mesures dans l'IC95 du modèle analytique Ĥ(K) ; valeurs cohérentes avec la section 5
- **Dépend de** : — · ancien identifiant : CK-F7
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### CK-09 — Granularité de la tâche

- **But** : Vérifier que le découpage de la tâche en unités (seuls instants où l'on peut sauvegarder) ne fausse pas les résultats.
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : nouveau
- **Mesures** : temps moyen Young / φ/K* / sans checkpoint pour 15 à 240 unités
- **Critère** : mesures dans l'IC95 du modèle analytique Ĥ(K) ; valeurs cohérentes avec la section 5
- **Dépend de** : — · ancien identifiant : CK-V2
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### CK-10 — Validité du modèle analytique H(K)

- **But** : Délimiter le domaine où le modèle analytique prédit correctement le temps de complétion (grille η × p).
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : article (Table 11), étendu
- **Mesures** : écart relatif (%) entre H(K*) et la simulation
- **Critère** : mesures dans l'IC95 du modèle analytique Ĥ(K) ; valeurs cohérentes avec la section 5
- **Dépend de** : — · ancien identifiant : CK-V1
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### CK-11 — Carte de rentabilité du checkpoint

- **But** : Situer la solution pour des pannes réalistes : gain selon le MTBF (20 s à 24 h) et la durée de la tâche (30 s à 24 h).
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : nouveau
- **Mesures** : gain (%) selon MTBF, durée de la tâche et φc ; vérification Monte-Carlo
- **Critère** : mesures dans l'IC95 du modèle analytique Ĥ(K) ; valeurs cohérentes avec la section 5
- **Dépend de** : — · ancien identifiant : CK-R1
- **Sorties** : data.csv, summary.json, summary.md, graphiques

## GC — Article — GP + checkpointing (11 tests)

### GC-01 — Coût réel de sauvegarde et de restauration de l'état GP

- **But** : Remplacer le φc supposé (0,5 s) par une mesure : taille de l'état GP et temps réels de sauvegarde, de transfert et de restauration sur la machine.
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : nouveau
- **Mesures** : taille (Ko), sauvegarde, restauration, transfert (ms), durée d'une génération
- **Critère** : reprise exacte ; gains du checkpoint cohérents avec la section 5
- **Dépend de** : — · ancien identifiant : GC-M1
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### GC-02 — GP checkpointé sans panne

- **But** : Chiffrer le surcoût des sauvegardes sur GP quand rien ne tombe et vérifier que la loi produite est identique à celle obtenue sans checkpoint.
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : nouveau
- **Mesures** : temps CVM, checkpoints, surcoût (%), loi identique
- **Critère** : reprise exacte ; gains du checkpoint cohérents avec la section 5
- **Dépend de** : — · ancien identifiant : GC-N1
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### GC-03 — Exactitude de la reprise de GP

- **But** : Prouver qu'après rollbacks et redémarrages, sous pannes fréquentes, GP retrouve exactement la loi et le θ de l'exécution sans panne.
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : nouveau (abstract de l'article)
- **Mesures** : loi et θ identiques, cohérence du comptage des évaluations (verdict)
- **Critère** : reprise exacte ; gains du checkpoint cohérents avec la section 5
- **Dépend de** : — · ancien identifiant : GC-V1
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### GC-04 — GP sous pannes : configuration de référence

- **But** : Mesurer le bénéfice principal annoncé par l'article : réduction du temps CVM et des évaluations recalculées, sur des runs appariés (sans checkpoint, Young, une sauvegarde par génération).
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : article (abstract : 56,73 % et 92,34 %)
- **Mesures** : temps CVM, évaluations recalculées, travail perdu, gains appariés, distribution, loi identique
- **Critère** : reprise exacte ; gains du checkpoint cohérents avec la section 5
- **Dépend de** : — · ancien identifiant : GC-F1
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### GC-05 — GP sous pannes : taux de panne et distribution

- **But** : Montrer comment le gain évolue avec η et comment le checkpoint supprime les pires cas (médiane, centiles, pire run).
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : nouveau
- **Mesures** : temps CVM, évaluations recalculées, gains, centiles
- **Critère** : reprise exacte ; gains du checkpoint cohérents avec la section 5
- **Dépend de** : — · ancien identifiant : GC-F2
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### GC-06 — GP sous pannes : durée de l'optimisation

- **But** : Isoler l'effet de la durée de l'optimisation (arrêt par stagnation désactivé) : à partir de quelle durée relative au MTBF le checkpoint de GP est rentable.
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : nouveau
- **Mesures** : gain en temps et en évaluations selon la durée
- **Critère** : reprise exacte ; gains du checkpoint cohérents avec la section 5
- **Dépend de** : — · ancien identifiant : GC-F3
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### GC-07 — GP sous pannes : restaurations échouées

- **But** : Mesurer pour GP l'effet d'une restauration non fiable et vérifier la correction de la reprise dans ce cas.
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : nouveau
- **Mesures** : temps CVM, restaurations échouées, gains
- **Critère** : reprise exacte ; gains du checkpoint cohérents avec la section 5
- **Dépend de** : — · ancien identifiant : GC-F4
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### GC-08 — GP sous pannes : coût de sauvegarde

- **But** : Situer le seuil de coût de sauvegarde au-delà duquel checkpointer GP n'est plus rentable.
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : nouveau
- **Mesures** : temps CVM, sauvegardes interrompues, gains
- **Critère** : reprise exacte ; gains du checkpoint cohérents avec la section 5
- **Dépend de** : — · ancien identifiant : GC-F5
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### GC-09 — Checkpoint contre redondance

- **But** : Comparer le checkpoint aux solutions classiques (CVM de secours à chaud, réplication active) en temps et en ressources consommées, faute de travail publié comparable.
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : nouveau
- **Mesures** : temps CVM, gain, CVM·s consommées, évaluations recalculées
- **Critère** : reprise exacte ; gains du checkpoint cohérents avec la section 5
- **Dépend de** : — · ancien identifiant : GC-F6
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### GC-10 — Effet du checkpoint sur la commande en boucle fermée

- **But** : Traduire le gain de calcul en qualité de commande : erreur de suivi supplémentaire due au délai de déploiement de la loi GP (loi de repli jusqu'au déploiement), avec et sans checkpoint.
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : nouveau (section 5.5)
- **Mesures** : erreur de suivi supplémentaire (IAE), gain apparié, 99ᵉ centile, selon η
- **Critère** : reprise exacte ; gains du checkpoint cohérents avec la section 5
- **Dépend de** : GC-05 · ancien identifiant : GC-B1
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### GC-11 — Ré-optimisation après un changement du procédé

- **But** : Évaluer le scénario complet de l'article : le procédé change, l'ancienne loi se dégrade, GP ré-optimise la loi sur une CVM qui tombe en panne ; mesurer le temps jusqu'au déploiement et l'erreur de suivi cumulée, avec et sans checkpoint.
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : nouveau
- **Mesures** : θ ancienne / nouvelle loi, temps CVM, erreur de suivi supplémentaire, gains appariés
- **Critère** : reprise exacte ; gains du checkpoint cohérents avec la section 5
- **Dépend de** : GP-01
- **Sorties** : data.csv, summary.json, summary.md, graphiques

## AR — Article — reproduction des tables de l'article (9 tests)

### AR-01 — Génération de la loi (Table 3)

- **But** : Rejouer la génération de la Table 3 (GP graine 43, population 40, 50 générations ; PID-DE) et comparer aux valeurs publiées.
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : article (Table 3, éq. 21)
- **Mesures** : θ GP, θ PID-DE, loi obtenue
- **Critère** : écart aux tables de l'article expliqué valeur par valeur
- **Dépend de** : — · ancien identifiant : AR-T3
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### AR-02 — Performance nominale (Table 4, Fig. 11)

- **But** : Vérifier que le simulateur reproduit la Table 4 (PID, PID-DE, loi GP (21) sur 10 s).
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : article (Table 4, Fig. 11)
- **Mesures** : IAE, ISE, dépassement, montée, réponse, erreur finale, Eσ ; courbes σ(t)
- **Critère** : écart aux tables de l'article expliqué valeur par valeur
- **Dépend de** : AR-01 · ancien identifiant : AR-T4
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### AR-03 — Perturbation à 6 s (Table 5, Fig. 12)

- **But** : Vérifier que le simulateur reproduit la Table 5 (choc de −0,5 à 6 s, simulation de 12 s).
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : article (Table 5, Fig. 12)
- **Mesures** : temps de récupération, écart maximal, IAE après
- **Critère** : écart aux tables de l'article expliqué valeur par valeur
- **Dépend de** : AR-01 · ancien identifiant : AR-T5
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### AR-04 — Bruit de mesure 10 % (Table 6, Fig. 13)

- **But** : Vérifier que le simulateur reproduit la Table 6 (bruit 0,1, 5 tirages, moyenne ± écart-type).
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : article (Table 6, Fig. 13)
- **Mesures** : ISE, chatter, Eσ
- **Critère** : écart aux tables de l'article expliqué valeur par valeur
- **Dépend de** : AR-01 · ancien identifiant : AR-T6
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### AR-05 — Avec et sans checkpoint (Table 7, Fig. 14)

- **But** : Vérifier que le simulateur reproduit la Table 7 (200 runs Monte-Carlo, graine 7).
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : article (Table 7, Fig. 14)
- **Mesures** : temps moyen, gain
- **Critère** : écart aux tables de l'article expliqué valeur par valeur
- **Dépend de** : — · ancien identifiant : AR-T7
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### AR-06 — Taux de panne (Table 8, Fig. 15)

- **But** : Vérifier que le simulateur reproduit la Table 8 (η ∈ {0 ; 0,01 ; 0,05}).
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : article (Table 8, Fig. 15)
- **Mesures** : K*, Iopt, H(K*), MC avec et sans checkpoint
- **Critère** : écart aux tables de l'article expliqué valeur par valeur
- **Dépend de** : — · ancien identifiant : AR-T8
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### AR-07 — Coût de sauvegarde (Table 9, Fig. 16)

- **But** : Vérifier que le simulateur reproduit la Table 9 (φc de 0,1 à 10 s).
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : article (Table 9, Fig. 16)
- **Mesures** : K*, Iopt, MC K*, MC Young, gain
- **Critère** : écart aux tables de l'article expliqué valeur par valeur
- **Dépend de** : — · ancien identifiant : AR-T9
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### AR-08 — Fiabilité de la restauration (Table 10, Fig. 17)

- **But** : Vérifier que le simulateur reproduit la Table 10 (p de 0 à 1).
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : article (Table 10, Fig. 17)
- **Mesures** : H(K*), MC avec et sans, travail perdu, gain
- **Critère** : écart aux tables de l'article expliqué valeur par valeur
- **Dépend de** : — · ancien identifiant : AR-T10
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### AR-09 — Modèle contre Monte-Carlo (Table 11, Fig. 18)

- **But** : Vérifier que le simulateur reproduit la Table 11 (quatre configurations).
- **Question / hypothèses / limites** : QA / — / —
- **Protocole** : article (Table 11, Fig. 18)
- **Mesures** : H(K*), MC, ΔH
- **Critère** : écart aux tables de l'article expliqué valeur par valeur
- **Dépend de** : — · ancien identifiant : AR-T11
- **Sorties** : data.csv, summary.json, summary.md, graphiques

# Partie II — GP et ses variantes

## A — Référence : GP de l'article (3 tests)

### A-01 — Ligne de base : GP standard de l'article

- **But** : Établir la référence de toute la campagne : GP de l'article, sans aucune modification, sur 30 graines (population 40, 50 générations), comparé au PID optimisé par évolution différentielle (PID-DE).
- **Question / hypothèses / limites** : Q0 / — / —
- **Protocole** : plant masse-ressort de l'article (m = 1, k = 2, c = 0,3), graines 43 à 72, PID-DE de même budget
- **Mesures** : θ, IAE, dépassement, erreur finale, énergie ∫σ², chatter, évaluations, générations, raison d'arrêt
- **Critère** : θ médian de GP du même ordre que la campagne précédente (GP-01) ; toutes les lois exécutables
- **Dépend de** : — · équivalent pour GP seul dans la partie I : GP-01
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### A-02 — Non-régression du GP standard

- **But** : Vérifier que l'ajout des variantes ne modifie pas GP : la fabrique make_engine('standard') et le moteur hybride sans enrichissement donnent, graine par graine, exactement la même loi et le même θ que le GPEngine d'origine.
- **Question / hypothèses / limites** : Q0 / — / —
- **Protocole** : mêmes graines que A-01 ; trois chemins de code comparés
- **Mesures** : loi et θ identiques (verdict par graine)
- **Critère** : 100 % des graines identiques (sinon la campagne est invalide)
- **Dépend de** : —
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### A-03 — Constitution de la base de cas (SVM)

- **But** : Construire la base de cas utilisée par C : plants historiques du même type (m, k, c tirés à ×/÷ 1,5 du nominal), une loi GP standard et les 10 meilleures lois de la population finale par plant, stockées en JSON comme dans une SVM.
- **Question / hypothèses / limites** : Q4 / H-C / L5
- **Protocole** : 20 plants historiques (graine 2024), GP standard graine 43
- **Mesures** : nombre de cas, θ de chaque cas, distance au procédé nominal, taille (Ko)
- **Critère** : base complète ; aucun cas identique au procédé nominal
- **Dépend de** : —
- **Sorties** : casebase.json, data.csv, summary, graphique des distances

## B — Qualité et fiabilité de la recherche (6 tests)

### B-01 — Qualité nominale des lois par variante (ablation)

- **But** : Comparer les huit configurations (GP et ses variantes seules ou combinées) dans les conditions de l'article : même population, mêmes générations, même arrêt par stagnation, mêmes graines.
- **Question / hypothèses / limites** : Q1 / H-M, H-R, H-C, H-X / L1, L2
- **Protocole** : 8 configurations × 30 graines appariées, plant nominal, base de cas A-03
- **Mesures** : θ, IAE, dépassement, erreur finale, énergie, chatter, évaluations, temps de calcul ; lois (laws.json)
- **Critère** : variante meilleure si θ médian plus bas et Wilcoxon apparié p < 0,05 (F-02)
- **Dépend de** : A-01, A-03
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### B-02 — Convergence à budget d'évaluations égal

- **But** : Rendre la comparaison équitable : chaque configuration dispose du même nombre d'évaluations de θ (3 000), arrêt par stagnation désactivé ; courbe θ(évaluations) et nombre d'évaluations pour atteindre une cible.
- **Question / hypothèses / limites** : Q1 / H-M, H-R, H-C / L1, L5
- **Protocole** : cible θ* = θ médian de GP en A-01 ; 8 configurations × 30 graines
- **Mesures** : θ final, θ(évaluations) médian, aire sous la courbe, évaluations pour atteindre la cible θ*
- **Critère** : à budget égal, θ final plus bas ou cible atteinte avec ≥ 20 % d'évaluations en moins
- **Dépend de** : A-01, A-03
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### B-03 — Fiabilité : dispersion entre exécutions et pire cas

- **But** : Mesurer la limite L3 : dispersion de θ entre graines, pire run, probabilité d'obtenir une loi de bonne qualité, à partir des runs de B-01.
- **Question / hypothèses / limites** : Q2 / H-R, H-C / L1, L3
- **Protocole** : réanalyse de B-01
- **Mesures** : écart-type, écart interquartile, 90ᵉ centile et pire θ, P(θ ≤ θ*), taux d'arrêt par stagnation
- **Critère** : écart interquartile et 90ᵉ centile plus bas que GP
- **Dépend de** : B-01
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### B-04 — Sensibilité aux hyperparamètres des variantes

- **But** : Vérifier que le gain d'une variante ne tient pas à un réglage particulier : un paramètre varié à la fois autour du réglage nominal (M : période et budget DE ; R : exploration ε ; C : nombre de cas k et part de la population issue des cas).
- **Question / hypothèses / limites** : Q1 / H-M, H-R, H-C / —
- **Protocole** : M : période {2, 5, 10}, budget {30, 60, 120} ; R : ε {0,05 ; 0,15 ; 0,3} ; C : k {1, 3, 5}, part {0,25 ; 0,5 ; 0,75}
- **Mesures** : θ médian et évaluations pour chaque réglage
- **Critère** : conclusion de B-01 inchangée sur toute la plage
- **Dépend de** : A-03
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### B-05 — Effet du budget de calcul

- **But** : Situer l'intérêt des variantes selon la puissance disponible sur la CVM : budgets d'évaluations de 500 à 4 000 pour GP et les variantes seules et complète.
- **Question / hypothèses / limites** : Q1 / H-M, H-R, H-C / L5
- **Protocole** : budgets {500, 1000, 2000, 4000} évaluations ; GP, GP-M, GP-R, GP-C, GP-MCR
- **Mesures** : θ médian ± IC95 selon le budget
- **Critère** : budget minimal à partir duquel une variante est meilleure que GP
- **Dépend de** : A-03
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### B-06 — Complexité des lois (bloat) et lisibilité

- **But** : Mesurer la limite L4 : taille, profondeur et nombre de constantes des lois produites, rapportés à leur qualité ; une loi plus courte est plus facile à vérifier et à déployer.
- **Question / hypothèses / limites** : Q2 / — / L4
- **Protocole** : réanalyse des lois de B-01
- **Mesures** : nœuds, profondeur, constantes, θ par nœud
- **Critère** : taille médiane non supérieure à GP à qualité égale ou meilleure
- **Dépend de** : B-01
- **Sorties** : data.csv, summary.json, summary.md, graphiques

## C — Robustesse des lois produites (6 tests)

### C-01 — Robustesse au bruit de mesure

- **But** : Vérifier que les lois des variantes ne gagnent pas en θ au prix d'une commande plus agitée sous bruit.
- **Question / hypothèses / limites** : Q3 / — / —
- **Protocole** : lois de B-01 ; bruit {0 ; 0,02 ; 0,05 ; 0,1}
- **Mesures** : IAE, énergie, chatter, erreur finale pour un bruit de 0 à 0,1
- **Critère** : dégradation sous bruit non supérieure à celle de GP
- **Dépend de** : B-01 · équivalent pour GP seul dans la partie I : GP-04
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### C-02 — Rejet de perturbation

- **But** : Mesurer le retour à la consigne après un choc sur la position en régime établi.
- **Question / hypothèses / limites** : Q3 / — / —
- **Protocole** : lois de B-01 ; chocs {0,2 ; 0,5 ; 1} à t = 10 s, simulation de 25 s
- **Mesures** : temps de retour dans la bande des 5 %, écart maximal, IAE après le choc
- **Critère** : temps de retour non supérieur à celui de GP
- **Dépend de** : B-01 · équivalent pour GP seul dans la partie I : GP-05
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### C-03 — Tolérance au retard réseau de l'edge

- **But** : Mesurer la tolérance des lois au retard aller-retour plant–CVM.
- **Question / hypothèses / limites** : Q3 / — / —
- **Protocole** : lois de B-01 ; retard {0, 50, 100, 200, 400} ms
- **Mesures** : IAE, dépassement, part de lois instables
- **Critère** : part de lois instables à 200 ms non supérieure à GP
- **Dépend de** : B-01 · équivalent pour GP seul dans la partie I : GP-08
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### C-04 — Sensibilité aux variations du procédé

- **But** : Mesurer la dégradation d'une loi apprise sur le procédé nominal quand m, k ou c changent (motive la ré-optimisation en ligne de l'axe D).
- **Question / hypothèses / limites** : Q3 / — / —
- **Protocole** : lois de B-01 ; m, k, c × {0,5 ; 0,75 ; 1,5 ; 2}
- **Mesures** : θ, IAE, part de lois divergentes
- **Critère** : θ relatif non supérieur à GP
- **Dépend de** : B-01 · équivalent pour GP seul dans la partie I : GP-07
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### C-05 — Stabilité sur un horizon long

- **But** : Vérifier que les lois, optimisées sur 10 s, restent stables sur 200 s (une loi qui dérive ne doit pas être déployée).
- **Question / hypothèses / limites** : Q3 / — / —
- **Protocole** : lois de B-01 ; critère : erreur à 200 s ≤ max(0,2 ; 3 × erreur à 10 s)
- **Mesures** : erreur moyenne des 10 dernières secondes à 10 s et à 200 s, part de lois instables
- **Critère** : part de lois stables non inférieure à GP
- **Dépend de** : B-01
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### C-06 — Généralité sur d'autres procédés

- **But** : Vérifier que les constats valent pour d'autres procédés : moteur à courant continu, procédé instable, réservoir non linéaire (GP et variantes seules, sans base de cas pour ces procédés).
- **Question / hypothèses / limites** : Q1 / H-M, H-R / —
- **Protocole** : 3 procédés × GP, GP-M, GP-R, GP-MR × 10 graines
- **Mesures** : θ, IAE, dépassement, énergie, divergences
- **Critère** : classement des variantes identique sur au moins 2 procédés sur 3
- **Dépend de** : — · équivalent pour GP seul dans la partie I : GP-09
- **Sorties** : data.csv, summary.json, summary.md, graphiques

## D — Ré-optimisation en ligne (5 tests)

### D-01 — Ré-optimisation après un changement du procédé

- **But** : Reproduire le scénario de l'article (section 4.1) : le procédé change (raideur doublée), la loi en place se dégrade, GP ré-optimise. Comparer le démarrage à froid, le démarrage depuis la population stockée (article) et l'initialisation à base de cas, avec et sans M et R.
- **Question / hypothèses / limites** : Q4 / H-C, H-M, H-R / L5
- **Protocole** : k : 2 → 4 ; stratégies froid / population stockée / CBL ; 8 configurations ; 30 runs
- **Mesures** : θ après G générations, évaluations pour retrouver la qualité de la loi d'origine, θ de l'ancienne loi
- **Critère** : évaluations jusqu'à la cible réduites d'au moins 20 % par rapport au froid
- **Dépend de** : A-03 · équivalent pour GP seul dans la partie I : GC-11
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### D-02 — Proximité des cas et transfert négatif

- **But** : Mesurer comment l'intérêt de C dépend de la distance entre le nouveau procédé et les cas de la base, et détecter un éventuel transfert négatif (cas éloignés qui ralentissent la recherche).
- **Question / hypothèses / limites** : Q4 / H-C / L5
- **Protocole** : procédés cibles à distance croissante de la base (×1,1 à ×3 sur k) ; GP contre GP-C
- **Mesures** : θ final et évaluations jusqu'à la cible selon la distance du cas le plus proche
- **Critère** : aucun transfert négatif significatif ; distance au-delà de laquelle C n'apporte plus rien
- **Dépend de** : A-03
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### D-03 — Taille de la base de cas

- **But** : Mesurer le gain de C selon le nombre de cas disponibles (base qui se remplit au fil de l'exploitation).
- **Question / hypothèses / limites** : Q4 / H-C / L5
- **Protocole** : sous-bases de A-03 ; GP-C
- **Mesures** : θ final et évaluations jusqu'à la cible pour 0, 1, 3, 5, 10, 20 cas
- **Critère** : gain croissant puis stable avec la taille de la base
- **Dépend de** : A-03
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### D-04 — Cycle complet en ligne : déclenchement, ré-optimisation, remplacement

- **But** : Évaluer de bout en bout le mécanisme de l'article par variante : détection de la dégradation (seuil sur l'erreur de suivi), ré-optimisation sur la CVM (durée = évaluations × 0,0125 s), règle de remplacement (nouvelle loi déployée seulement si meilleure et stable sur un horizon long).
- **Question / hypothèses / limites** : Q4 / H-C, H-M, H-R, H-X / —
- **Protocole** : changement k : 2 → 4 à t = 0 ; 8 configurations × 30 runs
- **Mesures** : temps de détection, temps jusqu'au déploiement, erreur de suivi supplémentaire, lois rejetées
- **Critère** : erreur de suivi supplémentaire plus basse que GP (Wilcoxon apparié)
- **Dépend de** : A-03
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### D-05 — Sensibilité du déclencheur de la ré-optimisation

- **But** : Régler le déclencheur de l'article (éq. trigger) : pour une fenêtre W et un seuil θ_th = (1 + τ) × coût au déploiement, mesurer le délai de détection d'un changement du procédé et les fausses alertes sans changement, sans puis avec bruit de mesure.
- **Question / hypothèses / limites** : Q4 / — / —
- **Protocole** : k : 2 → 4 ; W ∈ {100 ; 200 ; 400} pas, τ ∈ {0,1 ; 0,2 ; 0,5} ; loi GP standard, 30 runs
- **Mesures** : taux et délai de détection, taux de fausses alertes, sans et avec bruit de mesure 0,1
- **Critère** : réglage de D-04 (W = 200, τ = 0,2) : détection 100 % et fausses alertes sous bruit ≤ 5 %
- **Dépend de** : —
- **Sorties** : data.csv, summary.json, summary.md, graphiques

## E — Compatibilité avec le checkpointing (4 tests)

### E-01 — Exactitude de la reprise par variante

- **But** : Prouver qu'après rollbacks et redémarrages, sous pannes fréquentes (η = 0,2 s⁻¹), chaque variante retrouve exactement la loi et le θ de l'exécution sans panne (état du bandit RL et de la DE compris), avec des restaurations fiables (p = 1) puis non fiables (p = 0,5).
- **Question / hypothèses / limites** : Q5 / H-K / —
- **Protocole** : 8 configurations × 10 graines × p ∈ {1 ; 0,5}
- **Mesures** : loi et θ identiques, évaluations utiles identiques
- **Critère** : 100 % des runs identiques (bloquant)
- **Dépend de** : A-03 · équivalent pour GP seul dans la partie I : GC-03
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### E-02 — Taille et coût de l'état sauvegardé

- **But** : Mesurer ce que chaque variante ajoute à l'état GP sauvegardé en SVM (table Q du bandit, journal des actions) et les temps réels de sérialisation, sauvegarde et restauration.
- **Question / hypothèses / limites** : Q5 / H-K / —
- **Protocole** : 8 configurations ; état après 1, 10 et 50 générations
- **Mesures** : taille (Ko), sérialisation, sauvegarde, restauration (ms), durée simulée d'une génération
- **Critère** : surcoût d'état ≤ 10 % de l'état GP
- **Dépend de** : A-03 · équivalent pour GP seul dans la partie I : GC-01
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### E-03 — Gain du checkpoint sous pannes par variante

- **But** : Vérifier que le bénéfice principal de l'article (temps CVM et évaluations recalculées réduits) est conservé pour chaque variante, avec une durée d'unité proportionnelle aux évaluations réellement faites.
- **Question / hypothèses / limites** : Q5 / H-K / —
- **Protocole** : η = 0,05 ; φc = 0,5 ; p = 0,9 ; 8 configurations × 100 runs appariés
- **Mesures** : temps CVM, évaluations recalculées, gains appariés sans checkpoint / Young / une sauvegarde par génération
- **Critère** : gain du checkpoint significatif (IC95 > 0) pour toutes les variantes
- **Dépend de** : A-03 · équivalent pour GP seul dans la partie I : GC-04
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### E-04 — Ré-optimisation sous pannes

- **But** : Combiner D et E : la ré-optimisation après un changement du procédé s'exécute sur une CVM qui tombe en panne ; temps jusqu'au déploiement par variante, avec et sans checkpoint.
- **Question / hypothèses / limites** : Q5 / H-K, H-C / —
- **Protocole** : k : 2 → 4 ; η = 0,05 ; stratégies sans checkpoint / Young ; 8 configurations
- **Mesures** : temps jusqu'au déploiement, pannes, évaluations recalculées, gains appariés
- **Critère** : variante + checkpoint plus rapide que GP + checkpoint
- **Dépend de** : A-03
- **Sorties** : data.csv, summary.json, summary.md, graphiques

## F — Coût, comparaison statistique et choix (3 tests)

### F-01 — Coût de calcul des variantes

- **But** : Chiffrer le prix des enrichissements : évaluations, temps réel et temps CVM simulé par run, part des évaluations consommées par la DE, surcoût relatif à GP.
- **Question / hypothèses / limites** : Q6 / — / L5
- **Protocole** : réanalyse de B-01
- **Mesures** : évaluations, temps réel (s), temps CVM simulé (s), part DE (%), surcoût (%)
- **Critère** : surcoût ≤ ×2 par rapport à GP
- **Dépend de** : B-01
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### F-02 — Comparaison statistique avec GP

- **But** : Décider sans ambiguïté si chaque variante est meilleure, équivalente ou moins bonne que GP : tests de Wilcoxon appariés par graine (correction de Holm) et taille d'effet (δ de Cliff) sur les critères clés.
- **Question / hypothèses / limites** : Q6 / H-M, H-R, H-C, H-X / —
- **Protocole** : B-01, B-02, C-01, D-04
- **Mesures** : p ajustés, δ de Cliff, verdict par critère (θ nominal, θ à budget égal, IAE sous bruit, ré-optimisation)
- **Critère** : seuil α = 0,05 après correction de Holm
- **Dépend de** : B-01, B-02, C-01, D-04
- **Sorties** : data.csv, summary.json, summary.md, graphiques

### F-03 — Synthèse multicritère et choix de la solution

- **But** : Choisir la solution à retenir : score multicritère pondéré (qualité, fiabilité, robustesse, ré-optimisation, coût) sous contraintes éliminatoires (reprise exacte E-01, stabilité C-05, surcoût F-01).
- **Question / hypothèses / limites** : Q6 / H-X / —
- **Protocole** : poids : qualité 0,30 ; ré-optimisation 0,25 ; fiabilité 0,15 ; robustesse 0,15 ; coût 0,15
- **Mesures** : score par critère et global, classement, solution retenue et justification
- **Critère** : solution retenue = meilleur score parmi les variantes admissibles ; GP si aucune ne l'est
- **Dépend de** : B-01, B-02, B-03, C-01, C-05, D-04, E-01, F-01, F-02
- **Sorties** : data.csv, summary.json, summary.md, graphiques
