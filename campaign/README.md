# Campagne de tests d'EdgeControl — 68 tests en deux parties

| Partie | Axes | Tests | Contenu |
|---|---|---|---|
| I — campagne de l'article | GP, CK, GC, AR | 41 | tests de la section 5 de l'article, conservés sans modification |
| II — GP et ses variantes | A à F | 27 | évaluation de GP standard et des variantes M, R, C, choix de la solution |

Correspondance avec les 22 tests de l'article : `paper/PAPER_TESTS.md`.

Les deux parties sont indépendantes et se lancent ensemble (`tout_lancer.bat`) ou séparément
(`lancer_tests.bat article`, `lancer_tests.bat variantes`). La suite décrit la partie II.

## Partie II — GP et ses variantes

GP standard (celui de l'article) est conservé sans modification. Trois enrichissements sont évalués, seuls
et combinés (huit configurations), et la solution à retenir est choisie à la fin de la campagne (F-03) :

| Code | Variante | Principe | Limite de GP visée |
|---|---|---|---|
| GP | GP standard | algorithme de l'article, inchangé (référence) | — |
| M | GP mémétique | évolution différentielle (DE) sur les constantes des meilleures lois | L2 réglage des constantes |
| R | GP + apprentissage par renforcement | bandit ε-glouton qui choisit à chaque génération le profil d'opérateurs | L1 stagnation, L3 variabilité |
| C | GP + base de cas (CBL) | population initiale issue des lois des plants les plus proches (cas stockés en SVM) | L5 démarrage à froid |

Combinaisons : GP-MR, GP-MC, GP-CR, GP-MCR. Le plan détaillé (questions Q0–Q6, hypothèses, limites, but,
protocole, mesures, critère, dépendances et sorties de chaque test) est dans
`resultats_tests/PLAN_DE_TESTS.md` et dans le rapport `Plan_de_tests_EdgeControl.docx`.

| Axe | Tests | Contenu |
|---|---|---|
| A | A-01 à A-03 | référence : GP de l'article, non-régression, constitution de la base de cas |
| B | B-01 à B-06 | qualité et fiabilité : ablation, budget égal, dispersion, hyperparamètres, budget de calcul, bloat |
| C | C-01 à C-06 | robustesse des lois : bruit, perturbation, retard réseau, variations du procédé, horizon long, autres procédés |
| D | D-01 à D-05 | ré-optimisation en ligne : démarrages comparés, proximité des cas, taille de la base, cycle complet, réglage du déclencheur |
| E | E-01 à E-04 | checkpointing : reprise exacte, état sauvegardé, gain sous pannes, ré-optimisation sous pannes |
| F | F-01 à F-03 | coût, tests statistiques (Wilcoxon + Holm, δ de Cliff), synthèse multicritère et choix |

## Lancement

**Tout lancer : double-cliquez sur `tout_lancer.bat`** (Linux / macOS : `./tout_lancer.sh`). Il installe
les dépendances si besoin, exécute les 68 tests (profil complet), reprend automatiquement après une
interruption et ouvre le dossier des résultats à la fin.

```
lancer_tests.bat                 tests pas encore terminés, profil complet (reprend après une interruption)
lancer_tests.bat rapide          vérification rapide de tout le plan (≈ 10 min, valeurs indicatives)
lancer_tests.bat article         partie I : les 41 tests de l'article
lancer_tests.bat variantes       partie II : les 27 tests « GP et ses variantes »
lancer_tests.bat tout            relance tous les tests
lancer_tests.bat GP-01 B-01      tests choisis (et leurs dépendances non terminées)
lancer_tests.bat D               un axe : GP, CK, GC, AR (partie I) ou A à F (partie II)
lancer_tests.bat etat            état des tests
lancer_tests.bat plan            plan de tests
lancer_tests.bat nettoyer        efface tous les résultats
option : --jobs N                nombre de processus (défaut : nombre de cœurs)
```

Durée du profil complet sur un PC à 12 cœurs (estimation) : partie I environ 5 à 6 h, partie II environ 1 à 2 h.

## Résultats (un seul répertoire)

```
resultats_tests/
├── PLAN_DE_TESTS.md         plan et matrice de traçabilité
├── RESULTATS_TESTS.xlsx     synthèse (avec question, hypothèses, critère) + une feuille par test
├── RAPPORT.md               rapport de tous les tests terminés
├── etat_tests.json          état de chaque test
├── A-03/casebase.json       base de cas (format SVM)
├── <ID>/                    data.csv, summary.md, summary.json, graphique.png
└── verification_rapide/     résultats du profil rapide (séparés des résultats complets)
```

## Conventions

Graine GP du run r : 43 + r ; graine des pannes : 7 + r ; toutes les configurations d'un même run partagent
la graine (comparaisons appariées). Coût d'une évaluation de θ : 25 MI sur 2 000 MIPS = 0,0125 s ; sous
l'exécuteur checkpointé, la durée d'une génération est proportionnelle aux évaluations qu'elle a réellement
coûtées. Moyennes ± IC95 ou médianes ; tests de Wilcoxon appariés, correction de Holm, α = 0,05.
Verdicts : OK, À DISCUTER (critère du test non atteint), ÉCHEC (test de validation bloquant), DÉCISION (F-03).

## Organisation du code

```
campaign/
├── catalog.py                    plan des 68 tests, questions, hypothèses, limites, traçabilité
├── catalog_article.py            partie I : catalogue des 41 tests de l'article (inchangé)
├── tests_gp.py · tests_checkpoint.py · tests_gp_checkpoint.py · tests_complements.py
│   tests_realisme.py · tests_article.py · plots_article.py      partie I (inchangés)
├── variants.py                   exécution des huit configurations, base de cas, statistiques
├── tests_reference.py            A-01 à A-03
├── tests_qualite.py              B-01 à B-06
├── tests_robustesse.py           C-01 à C-06
├── tests_reopt.py                D-01 à D-05
├── tests_checkpoint_variantes.py E-01 à E-04
├── tests_decision.py             F-01 à F-03
├── lancer.py · run_all.py · plots.py · consolidate.py · init_tests.py · status.py · status_tests.py
└── common.py                     plant de l'article, profils, statistiques, emplacement des résultats
```

Code des variantes dans l'application : `app/modules/gp/hybrid.py` (moteur hybride, `make_engine`) et
`app/modules/gp/casebase.py` (base de cas). Dans l'interface web : champ « Variante de GP » d'une expérience
et algorithme « GP hybride » des pipelines.
