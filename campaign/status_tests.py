"""Affiche l'état de la campagne : test, domaine, cas, état, durée, verdict, résultat clé.

Usage (depuis le dossier edge_control) :
    python -m campaign.status_tests              # tableau complet
    python -m campaign.status_tests --domain D   # un axe
    python -m campaign.status_tests --json       # sortie machine
"""
import argparse
import json
import sys

from . import status
from .catalog import CATALOG, DOMAINS

ICONS = {status.TODO: "·", status.RUNNING: "…", status.DONE: "✓", status.FAILED: "✗"}


def _dur(s):
    if s is None:
        return "—"
    return f"{s:.0f} s" if s < 120 else f"{s / 60:.1f} min"


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--domain", choices=sorted(DOMAINS))
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)

    st = status.load()
    if not st["tests"]:
        print("Campagne non initialisée : lancez d'abord python -m campaign.init_tests")
        return 1
    if a.json:
        print(json.dumps(st, indent=2, ensure_ascii=False))
        return 0

    counts = {}
    print(f"Profil : {st.get('profile')} · initialisée le {st.get('initialized')}\n")
    for dom, label in DOMAINS.items():
        if a.domain and dom != a.domain:
            continue
        print(f"== {label}")
        for spec in (t for t in CATALOG if t.domain == dom):
            t = st["tests"].get(spec.id, {"state": status.TODO})
            counts[t["state"]] = counts.get(t["state"], 0) + 1
            verdict = t.get("verdict") or ""
            prof = t.get("profile") or ""
            print(f" {ICONS.get(t['state'], '?')} {spec.id:<6} {spec.case:<10} {t['state']:<9} "
                  f"{_dur(t.get('duration_s')):>8}  {verdict:<8} {prof:<11} {spec.title}")
            if t.get("headline"):
                print(f"          → {t['headline']}")
            if t.get("error"):
                print(f"          ! {t['error']}")
        print()
    total = sum(1 for t in CATALOG if not a.domain or t.domain == a.domain)
    print("Bilan : " + " · ".join(f"{k} {v}" for k, v in counts.items()) + f"  (sur {total})")
    print("Colonne avant le titre : profil utilisé pour le test.")
    if counts.get(status.RUNNING):
        print("Un test « en cours » sans exécution active a été interrompu : relancez run_all.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
