"""Lance les tests de la campagne, enregistre les résultats, dessine les graphiques, écrit le rapport.

Usage (depuis le dossier edge_control) :
    python -m campaign.run_all                         # tous les tests, profil de l'initialisation
    python -m campaign.run_all --profile rapide        # profil imposé
    python -m campaign.run_all --only B-01 D-04       # certains tests (et leurs dépendances)
    python -m campaign.run_all --domain B              # un domaine
    python -m campaign.run_all --pending               # seulement les tests jamais terminés
    python -m campaign.run_all --skip-done             # ne relance pas les tests déjà terminés
    python -m campaign.run_all --jobs 4                # processus en parallèle (défaut : nb de cœurs)
    python -m campaign.run_all --plots-only            # redessine les graphiques depuis les résultats

Tout est écrit dans le répertoire unique edge_control/resultats_tests/ :
<ID>/data.csv (données brutes), summary.json, summary.md, *.png (graphiques) ;
RAPPORT.md, PLAN_DE_TESTS.md et RESULTATS_TESTS.xlsx (plan + synthèse + une feuille par test).
"""
import argparse
import re
import os
import sys
import time
import traceback

from . import consolidate, plots, status
from .catalog import CATALOG, DOMAINS, resolve
from .common import PROFILES, md_table, plots_dir, read_json, results_dir, write_json


def run_one(spec, profile_name, jobs):
    status.update(spec.id, state=status.RUNNING, started=status.now(), finished=None, error=None,
                  profile=profile_name)
    t0 = time.time()
    try:
        summary = spec.run(PROFILES[profile_name], jobs)
        summary.update({"id": spec.id, "title": spec.title, "domain": spec.domain, "case": spec.case,
                        "objective": spec.objective, "measures": spec.measures, "origin": spec.origin,
                        "profile": profile_name, "parameters": PROFILES[profile_name],
                        "duration_s": round(time.time() - t0, 1), "finished": status.now()})
        write_json(results_dir(spec.id) / "summary.json", summary)
        files = plots.render(spec.id, summary.get("plot"))
        (results_dir(spec.id) / "summary.md").write_text(_markdown(spec, summary, files), encoding="utf-8")
        status.update(spec.id, state=status.DONE, finished=summary["finished"], duration_s=summary["duration_s"],
                      verdict=summary.get("verdict"), headline=summary.get("headline"), plots=files)
        return True
    except Exception as exc:  # noqa: BLE001 — un test en échec n'arrête pas la campagne
        (results_dir(spec.id)).mkdir(parents=True, exist_ok=True)
        (results_dir(spec.id) / "error.txt").write_text(traceback.format_exc(), encoding="utf-8")
        status.update(spec.id, state=status.FAILED, finished=status.now(), duration_s=round(time.time() - t0, 1),
                      verdict=None, error=f"{type(exc).__name__}: {exc} (voir results/{spec.id}/error.txt)")
        return False


def _markdown(spec, s, files):
    lines = [f"# {spec.id} — {spec.title}", "",
             f"- **Domaine / cas** : {DOMAINS[spec.domain]} / {spec.case}",
             f"- **But** : {spec.objective}",
             f"- **Mesures** : {spec.measures}",
             f"- **Origine** : {spec.origin}",
             f"- **Profil** : {s['profile']} · durée {s['duration_s']} s · {s['finished']}",
             f"- **Verdict** : {s.get('verdict')}", "",
             f"**Résultat clé** : {s.get('headline')}", "", s.get("markdown", ""), ""]
    if files:
        lines += ["## Graphiques", ""] + [f"![{f}]({f})" for f in files]
    return "\n".join(lines) + "\n"


def write_report():
    st = status.load()
    rows, body = [], []
    for spec in CATALOG:
        t = st["tests"].get(spec.id, {})
        rows.append([spec.id, spec.case, spec.title, t.get("state", "—"), t.get("verdict") or "—",
                     t.get("headline") or t.get("error") or "—"])
        p = results_dir(spec.id) / "summary.md"
        if t.get("state") == status.DONE and p.exists():
            md = re.sub(r"!\[([^\]]*)\]\(([^/)]+\.png)\)", rf"![\1]({spec.id}/\2)", p.read_text(encoding="utf-8"))
            body.append(md.replace("# ", "## ", 1))
    text = [f"# Rapport des tests de performance EdgeControl", "",
            f"Profil : {st.get('profile')} · généré le {status.now()}", "",
            md_table(["Test", "Cas", "Titre", "État", "Verdict", "Résultat clé"], rows), "", "---", ""] + body
    path = results_dir() / "RAPPORT.md"
    path.write_text("\n".join(text), encoding="utf-8")
    return path


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--profile", choices=sorted(PROFILES))
    ap.add_argument("--only", nargs="+", metavar="ID")
    ap.add_argument("--domain", nargs="+", choices=sorted(DOMAINS))
    ap.add_argument("--pending", action="store_true", help="seulement les tests jamais terminés")
    ap.add_argument("--skip-done", action="store_true")
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    ap.add_argument("--plots-only", action="store_true")
    a = ap.parse_args(argv)

    st = status.load()
    if not st["tests"]:
        from . import init_tests
        init_tests.main(["--profile", a.profile or "complet"])
        st = status.load()
    profile = a.profile or st.get("profile") or "complet"
    if a.pending:
        a.only = (a.only or []) + [t.id for t in CATALOG
                                   if st["tests"].get(t.id, {}).get("state") != status.DONE]
        if not a.only:
            print("Tous les tests sont terminés.")
            return 0
    todo = resolve(a.only, a.domain)
    requested = {t.id for t in CATALOG if (a.only and t.id in a.only) or (a.domain and t.domain in a.domain)}

    if a.plots_only:
        for spec in todo:
            p = results_dir(spec.id) / "summary.json"
            if p.exists():
                files = plots.render(spec.id, read_json(p).get("plot"))
                print(f"{spec.id}: {len(files)} graphique(s)")
        write_report()
        print(f"Fichier de résultats : {consolidate.consolidate()}")
        return 0

    if not plots.HAVE_MPL:
        print("matplotlib absent : les résultats seront produits sans graphiques (pip install matplotlib).")
    print(f"Profil « {profile} » · {len(todo)} test(s) · {a.jobs} processus\n")
    failed = 0
    t_start = time.time()
    for i, spec in enumerate(todo, 1):
        state = status.load()["tests"].get(spec.id, {})
        done_here = state.get("state") == status.DONE and state.get("profile") == profile
        implicit = bool(a.only or a.domain) and spec.id not in requested  # ajouté comme dépendance
        done_any = state.get("state") == status.DONE
        if (done_here and a.skip_done) or (implicit and done_any):
            print(f"[{i}/{len(todo)}] {spec.id} déjà terminé — ignoré")
            continue
        missing = [d for d in spec.depends if status.load()["tests"].get(d, {}).get("state") != status.DONE]
        if missing:
            status.update(spec.id, state=status.FAILED, error=f"dépendance non terminée : {', '.join(missing)}")
            print(f"[{i}/{len(todo)}] {spec.id} ✗ dépendance non terminée : {', '.join(missing)}")
            failed += 1
            continue
        print(f"[{i}/{len(todo)}] {spec.id} {spec.title} …", flush=True)
        t0 = time.time()
        ok = run_one(spec, profile, a.jobs)
        t = status.load()["tests"][spec.id]
        if ok:
            print(f"      ✓ {time.time() - t0:.0f} s · {t.get('verdict')} · {t.get('headline')}")
        else:
            failed += 1
            print(f"      ✗ {t.get('error')}")
    report = write_report()
    results_file = consolidate.consolidate()
    print(f"\nTerminé en {(time.time() - t_start) / 60:.1f} min · {failed} échec(s)")
    print(f"Rapport : {report}")
    print(f"Fichier de résultats : {results_file}")
    print(f"Graphiques : {plots_dir()}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
