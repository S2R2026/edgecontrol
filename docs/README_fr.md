# EdgeControl — simulateur

Commande à distance de plants industriels sur l'edge : lois de commande apprises par
programmation génétique (GP), protégées par checkpoints (CVM → SVM).

GP standard (celui de l'article) est conservé sans modification. Trois variantes peuvent lui être
ajoutées, seules ou combinées, dans une expérience (champ « Variante de GP ») ou dans un pipeline
(algorithme « GP hybride ») : M, métaheuristique DE sur les constantes (GP mémétique) ; R, choix des
opérateurs par apprentissage par renforcement ; C, initialisation à base de cas à partir des lois
des plants les plus proches. Code : `app/modules/gp/hybrid.py` et `app/modules/gp/casebase.py`.

## Démarrage rapide

Prérequis : Python 3.10 ou plus récent.

* Windows : double-cliquer sur `installer.bat` (une fois), puis sur `demarrer.bat`.
* Linux / macOS : `./installer.sh` (une fois), puis `./demarrer.sh`.

Ouvrir ensuite http://127.0.0.1:5000 et créer un compte (le premier compte est administrateur).
La base `instance/edge.db` est créée au premier lancement (2 serveurs edge, 4 CVM, 1 SVM).

## Tests de performance

Le simulateur contient une campagne de 68 tests en deux parties : partie I, les 41 tests de la
campagne de l'article (inchangés) ; partie II, les 27 tests « GP et ses variantes » (référence,
qualité, robustesse, ré-optimisation en ligne, checkpointing, coût et choix de la solution).
Tout lancer : `tout_lancer.bat` (Windows) ou `./tout_lancer.sh` ; lancements ciblés : `lancer_tests.bat` ;
résultats : dossier `resultats_tests/`. Détails : `campaign/README.md` et `Plan_de_tests_EdgeControl.docx`.
