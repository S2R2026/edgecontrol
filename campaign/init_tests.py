"""Initialise la campagne : dossiers, vérification des dépendances, état « à faire » pour chaque test.

Usage (depuis le dossier edge_control) :
    python -m campaign.init_tests                    # profil « complet »
    python -m campaign.init_tests --profile rapide   # vérification rapide
    python -m campaign.init_tests --clean            # repart de zéro : efface résultats, graphiques et états
Sans --clean, les tests déjà terminés sont conservés et seuls les nouveaux tests sont ajoutés « à faire ».
"""
import argparse
import importlib
import importlib.metadata
import platform
import shutil
import sys

from . import status
from .catalog import CATALOG, DOMAINS
from .common import PROFILES, base_dir, plots_dir, results_dir


def _version(name):
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return "?"


def check_dependencies():
    report = []
    for name, required in (("flask", False), ("matplotlib", False), ("openpyxl", False)):
        try:
            mod = importlib.import_module(name)
            report.append((name, _version(name), "ok"))
        except ImportError:
            report.append((name, "absent", "requis" if required else
                           ("graphiques désactivés" if name == "matplotlib" else "facultatif")))
    # le simulateur lui-même doit s'importer
    try:
        from .catalog import CATALOG
        for mod in sorted({t.runner.split(":")[0] for t in CATALOG}):
            importlib.import_module(f"campaign.{mod}")
        report.append(("modules de la campagne", "-", "ok"))
    except Exception as exc:  # noqa: BLE001
        report.append(("modules de la campagne", "-", f"ERREUR : {exc}"))
    return report


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--profile", choices=sorted(PROFILES), default="complet")
    ap.add_argument("--clean", action="store_true", help="effacer les résultats et graphiques existants")
    a = ap.parse_args(argv)

    if a.clean:
        for d in (results_dir(), plots_dir()):
            if d.exists():
                shutil.rmtree(d)
    results_dir().mkdir(parents=True, exist_ok=True)
    plots_dir().mkdir(parents=True, exist_ok=True)
    for spec in CATALOG:
        results_dir(spec.id).mkdir(exist_ok=True)
        plots_dir(spec.id).mkdir(exist_ok=True)
    st = status.init(CATALOG, a.profile, keep=not a.clean)
    kept = [k for k, v in st["tests"].items() if v["state"] == status.DONE]

    print(f"Campagne initialisée dans {base_dir()}")
    print(f"  Python {platform.python_version()} · profil « {a.profile} » : {PROFILES[a.profile]}")
    print("  Dépendances :")
    for name, version, state in check_dependencies():
        print(f"    - {name:<24} {version:<10} {state}")
    print(f"  {len(CATALOG)} tests, dont {len(kept)} déjà terminés et conservés :")
    for dom, label in DOMAINS.items():
        ids = [t.id + ("✓" if t.id in kept else "") for t in CATALOG if t.domain == dom]
        print(f"    {label:<34} {', '.join(ids)}")
    print("    (✓ déjà terminé)")
    print("Étape suivante : python -m campaign.run_all   (ou le script campagne_lancer)")


if __name__ == "__main__":
    main()
