"""Point d'entrée unique des tests de performance (appelé par lancer_tests.bat / lancer_tests.sh).

    lancer_tests                    lance les tests pas encore terminés (profil complet), puis affiche l'état
    lancer_tests rapide             vérification rapide de tout le plan (quelques minutes, valeurs indicatives,
                                    rangées à part dans resultats_tests/verification_rapide)
    lancer_tests tout               relance tous les tests (profil complet)
    lancer_tests article            partie I : les 41 tests de la campagne de l'article (axes GP, CK, GC, AR)
    lancer_tests variantes          partie II : les 27 tests « GP et ses variantes » (axes A à F)
    lancer_tests GP-01 B-01         lance ces tests (et leurs dépendances non terminées)
    lancer_tests D                  lance un axe : GP, CK, GC, AR (partie I) ou A, B, C, D, E, F (partie II)
    lancer_tests etat               affiche l'état des tests
    lancer_tests plan               affiche le plan de tests
    lancer_tests nettoyer           efface tous les résultats

Options transmises telles quelles : --jobs N (processus en parallèle).
Résultats : edge_control/resultats_tests/ (un dossier par test, RAPPORT.md, RESULTATS_TESTS.xlsx).
"""
import os
import sys

from . import init_tests, run_all, status, status_tests
from .catalog import BY_ID, CATALOG, DOMAINS, PARTS, plan_markdown
from .common import base_dir


def _write_plan():
    base_dir().mkdir(parents=True, exist_ok=True)
    (base_dir() / "PLAN_DE_TESTS.md").write_text(plan_markdown(), encoding="utf-8")


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    args = list(sys.argv[1:] if argv is None else argv)
    extra = []
    if "--jobs" in args:
        i = args.index("--jobs")
        extra = args[i:i + 2]
        del args[i:i + 2]
    words = [a.lower() for a in args]

    if "aide" in words or "-h" in words or "--help" in words:
        print(__doc__)
        return 0
    if "plan" in words:
        print(plan_markdown())
        return 0
    if "etat" in words or "état" in words:
        return status_tests.main([])
    if "nettoyer" in words:
        init_tests.main(["--clean"])
        _write_plan()
        return 0

    profile = "rapide" if "rapide" in words else "complet"
    if profile == "rapide":
        # la vérification rapide a son propre sous-dossier : elle n'efface jamais les résultats complets
        os.environ["EDGE_CAMPAIGN_DIR"] = str(base_dir() / "verification_rapide")
    st = status.load()
    if not st["tests"]:
        init_tests.main(["--profile", profile])
    _write_plan()

    ids = [a.upper() for a in args if a.upper() in BY_ID]
    doms = [a.upper() for a in args if a.upper() in DOMAINS]
    if "article" in words:
        doms += PARTS["I"][1]
    if "variantes" in words:
        doms += PARTS["II"][1]
    unknown = [a for a in args if a.upper() not in BY_ID and a.upper() not in DOMAINS
               and a.lower() not in ("rapide", "complet", "tout", "article", "variantes")]
    if unknown:
        print(f"Argument(s) inconnu(s) : {', '.join(unknown)}\n")
        print(__doc__)
        return 2

    cmd = ["--profile", profile] + extra
    if ids:
        cmd += ["--only"] + ids
    elif doms:
        cmd += ["--domain"] + doms
    elif "tout" in words or profile == "rapide":
        pass                                   # tout le plan
    else:
        cmd += ["--pending"]                   # reprend là où la campagne s'est arrêtée
    print(f"Plan : {len(CATALOG)} tests · profil « {profile} » · résultats dans {base_dir()}\n")
    code = run_all.main(cmd)
    print()
    status_tests.main([])
    return code


if __name__ == "__main__":
    sys.exit(main())
