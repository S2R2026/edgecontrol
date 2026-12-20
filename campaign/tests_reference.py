"""Axe A — référence : GP de l'article inchangé (A-01), non-régression (A-02), base de cas (A-03)."""
from app.modules.control_law import terminals_for
from app.modules.gp import CaseBase, GPEngine, HybridConfig, HybridGPEngine, make_engine, plant_distance

from .common import (PLANT, fmt_ci, md_table, mean_ci, pmap, results_dir, run_pid_de, scenario_metrics_for,
                     write_csv, write_json)
from .variants import GP_SEED0, NOMINAL, Counter, build, gp_cfg, historical_plants, law_from, median, plant_eval, run

KEYS = ["theta", "iae", "overshoot", "steady_error", "energy", "chatter"]
LABELS = {"theta": "θ", "iae": "IAE", "overshoot": "Dépassement (%)", "steady_error": "Erreur finale",
          "energy": "Énergie ∫σ²", "chatter": "Chatter"}


def nominal_metrics(law_dict):
    tree = law_from(law_dict)
    m, _ = scenario_metrics_for(tree, {"duration": 10.0})
    return {k: m.get(k) for k in KEYS if k != "theta"} | {"diverged": m["diverged"]}


# ---------------------------------------------------------------------------- A-01
def _a01_job(args):
    profile, method, seed = args
    if method == "GP":
        r = run("standard", profile, seed)
        out = {"method": "GP", "seed": seed, "theta": r["theta"], "law": r["law"], "expression": r["law_text"],
               "evaluations": r["evaluations"], "generations": r["generations"], "stop_reason": r["stop_reason"],
               "size": r["size"]}
    else:
        r = run_pid_de(profile, seed)
        out = {"method": "PID-DE", "seed": seed, "theta": r["theta"], "law": r["law"], "expression": r["law_text"],
               "evaluations": None, "generations": r["generations"], "stop_reason": r["stop_reason"], "size": None}
    out.update(nominal_metrics(out["law"]))
    return out


def a01(spec, profile, jobs):
    seeds = [GP_SEED0 + i for i in range(profile["v_seeds"])]
    rows = pmap(_a01_job, [(profile, m, s) for m in ("GP", "PID-DE") for s in seeds], jobs)
    write_json(results_dir(spec.id) / "laws.json", {m: [{"seed": r["seed"], "law": r["law"], "theta": r["theta"]}
                                                        for r in rows if r["method"] == m] for m in ("GP", "PID-DE")})
    write_csv(results_dir(spec.id) / "data.csv", [{k: v for k, v in r.items() if k != "law"} for r in rows])
    stats = {m: {k: mean_ci([r[k] for r in rows if r["method"] == m]) for k in KEYS + ["evaluations"]}
             for m in ("GP", "PID-DE")}
    gp_theta = [r["theta"] for r in rows if r["method"] == "GP"]
    theta_star = median(gp_theta)
    stops = {}
    for r in rows:
        if r["method"] == "GP":
            stops[r["stop_reason"]] = stops.get(r["stop_reason"], 0) + 1
    table = md_table(["Méthode"] + [LABELS[k] for k in KEYS] + ["Évaluations"],
                     [[m] + [fmt_ci(stats[m][k], 4 if k in ("theta", "steady_error") else 2) for k in KEYS]
                      + [fmt_ci(stats[m]["evaluations"], 0)] for m in ("GP", "PID-DE")])
    return {"headline": f"GP standard : θ médian {theta_star:.4f}, moyen {fmt_ci(stats['GP']['theta'], 4)} ; "
                        f"PID-DE {fmt_ci(stats['PID-DE']['theta'], 4)} ({len(seeds)} graines)",
            "verdict": "OK" if all(r["theta"] < 1e5 for r in rows) else "À VÉRIFIER",
            "stats": stats, "theta_star": theta_star, "stop_reasons": stops,
            "markdown": f"GP de l'article sans modification (population {profile['v_pop']}, "
                        f"{profile['v_generations']} générations, arrêt par stagnation), graines {seeds[0]} à "
                        f"{seeds[-1]}. Moyenne ± IC95.\n\n{table}\n\nθ* (θ médian de GP) = {theta_star:.4f} : "
                        f"cible utilisée par B-02, B-03 et D. Raisons d'arrêt de GP : {stops}.",
            "plot": {"kind": "boxes", "title": "Ligne de base : GP de l'article et PID-DE (une loi par graine)",
                     "groups": ["GP", "PID-DE"], "metrics": KEYS, "labels": LABELS,
                     "data": {k: {m: [r[k] for r in rows if r["method"] == m] for m in ("GP", "PID-DE")}
                              for k in KEYS}}}


# ---------------------------------------------------------------------------- A-02
def _loop(e):
    e.initialize()
    while not e.done:
        e.step()
    return str(e.best), e.best_cost, e.evaluations


def _a02_job(args):
    profile, seed = args
    _, ev = plant_eval(*NOMINAL)
    cfg = gp_cfg(profile, seed)
    a = _loop(GPEngine(cfg, Counter(ev), terminals_for(2)))
    b = _loop(make_engine(cfg, Counter(ev), terminals_for(2), variant="standard"))
    c = _loop(HybridGPEngine(cfg, Counter(ev), terminals_for(2), hybrid=HybridConfig()))
    return {"seed": seed, "theta_engine": a[1], "theta_factory": b[1], "theta_hybrid_off": c[1],
            "evaluations": a[2], "same_factory": a == b, "same_hybrid_off": a == c, "law": a[0]}


def a02(spec, profile, jobs):
    rows = pmap(_a02_job, [(profile, GP_SEED0 + i) for i in range(profile["v_seeds"])], jobs)
    write_csv(results_dir(spec.id) / "data.csv", rows)
    n = len(rows)
    f, h = sum(r["same_factory"] for r in rows), sum(r["same_hybrid_off"] for r in rows)
    ok = f == n and h == n
    return {"headline": f"GP standard inchangé : fabrique {f}/{n}, moteur hybride sans enrichissement {h}/{n} "
                        f"graines identiques", "verdict": "OK" if ok else "ÉCHEC",
            "markdown": "Trois chemins de code exécutés avec la même graine : GPEngine (article), "
                        "make_engine('standard') et HybridGPEngine sans M, R ni C. Identique = même loi, même θ, "
                        "même nombre d'évaluations.\n\n"
                        + md_table(["Graine", "θ GPEngine", "θ fabrique", "θ hybride sans enrichissement",
                                    "Identiques"],
                                   [[r["seed"], f"{r['theta_engine']:.6f}", f"{r['theta_factory']:.6f}",
                                     f"{r['theta_hybrid_off']:.6f}",
                                     "oui" if r["same_factory"] and r["same_hybrid_off"] else "NON"] for r in rows]),
            "plot": None}


# ---------------------------------------------------------------------------- A-03
def _a03_job(args):
    profile, i, params = args
    eng, cnt, _ = build("standard", profile, GP_SEED0, params=params)
    eng.initialize()
    while not eng.done:
        eng.step()
    cb = CaseBase()
    cb.add_from_engine("mass_spring", params, eng, keep=10, label=f"H{i:02d}")
    return cb.cases[0]


def a03(spec, profile, jobs):
    plants = historical_plants(profile["cases"])
    cases = pmap(_a03_job, [(profile, i + 1, p) for i, p in enumerate(plants)], jobs)
    cb = CaseBase(cases)
    path = results_dir(spec.id) / "casebase.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(cb.to_json(), encoding="utf-8")
    rows = [{"case": c["label"], **c["params"], "theta": c["theta"], "law": str(law_from(c["law"])),
             "population_stored": len(c["population"]),
             "distance_nominal": plant_distance(PLANT["params"], c["params"])} for c in cases]
    write_csv(results_dir(spec.id) / "data.csv", rows)
    d = sorted(r["distance_nominal"] for r in rows)
    size_kb = path.stat().st_size / 1024
    return {"headline": f"{len(cases)} cas stockés ({size_kb:.0f} Ko) ; distance au procédé nominal de "
                        f"{d[0]:.3f} à {d[-1]:.3f}", "verdict": "OK" if d[0] > 0 else "ÉCHEC",
            "markdown": f"Plants historiques masse-ressort : m, k, c tirés log-uniformément à ×/÷ 1,5 du nominal "
                        f"(graine 2024), hors d'un voisinage de 5 % du procédé nominal. Pour chacun : GP standard "
                        f"(graine 43), meilleure loi et 10 meilleures lois de la population finale. Distance = "
                        f"moyenne quadratique des log-rapports des paramètres.\n\n"
                        + md_table(["Cas", "m", "k", "c", "θ", "Distance au nominal"],
                                   [[r["case"], r["m"], r["k"], r["c"], f"{r['theta']:.4f}",
                                     f"{r['distance_nominal']:.3f}"] for r in rows]),
            "plot": {"kind": "scatter", "title": "Base de cas : plants historiques (k, m) et distance au nominal",
                     "x": [r["k"] for r in rows], "y": [r["m"] for r in rows],
                     "c": [r["distance_nominal"] for r in rows], "xlabel": "raideur k", "ylabel": "masse m",
                     "mark": [PLANT["params"]["k"], PLANT["params"]["m"]], "clabel": "distance au nominal"}}
