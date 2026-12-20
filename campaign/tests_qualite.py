"""Axe B — qualité et fiabilité de la recherche : ablation des huit configurations (B-01), budget égal (B-02),
dispersion (B-03), hyperparamètres (B-04), budget de calcul (B-05), complexité des lois (B-06)."""
import csv

from .common import fmt_ci, md_table, mean_ci, pmap, read_json, results_dir, write_csv, write_json
from .tests_reference import KEYS, LABELS, nominal_metrics
from .variants import (GP_SEED0, ORDER, SHORT, load_casebase, median, quantile, run, wilcoxon)


def theta_star():
    return read_json(results_dir("A-01") / "summary.json")["theta_star"]


def read_rows(test_id):
    with open(results_dir(test_id) / "data.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k, v in list(r.items()):
            try:
                r[k] = float(v) if v not in ("", None) else None
            except ValueError:
                pass
    return rows


def _pct(a, b):
    return None if a is None or b in (None, 0) else 100 * (a - b) / b


def _vs_gp(rows, key, variants=ORDER, by="seed"):
    """Pour chaque variante : médiane, écart relatif de la médiane à GP (%), p de Wilcoxon apparié."""
    ref = {r[by]: r[key] for r in rows if r["variant"] == "standard"}
    out = {}
    for v in variants:
        mine = {r[by]: r[key] for r in rows if r["variant"] == v}
        common = sorted(set(ref) & set(mine))
        x, y = [mine[s] for s in common], [ref[s] for s in common]
        med, med_ref = median(x), median(y)
        out[v] = {"median": med, "delta_pct": _pct(med, med_ref),
                  "p": wilcoxon(x, y)[1] if v != "standard" else None,
                  "wins": sum(a < b for a, b in zip(x, y)), "n": len(common)}
    return out


# ---------------------------------------------------------------------------- B-01
def _b01_job(args):
    profile, variant, seed = args
    r = run(variant, profile, seed, casebase=load_casebase())
    row = {k: r[k] for k in ("variant", "label", "theta", "evaluations", "generations", "stop_reason", "wall_s",
                             "size", "depth", "constants", "local_search_evaluations", "cases_used",
                             "case_distance")}
    row["seed"] = seed
    row.update(nominal_metrics(r["law"]))
    row["expression"], row["_law"] = r["law_text"], r["law"]
    if r.get("actions"):
        row["actions"] = r["actions"]
    return row


def b01(spec, profile, jobs):
    seeds = [GP_SEED0 + i for i in range(profile["v_seeds"])]
    rows = pmap(_b01_job, [(profile, v, s) for v in ORDER for s in seeds], jobs)
    write_json(results_dir(spec.id) / "laws.json",
               {v: [{"seed": r["seed"], "law": r["_law"], "theta": r["theta"]} for r in rows if r["variant"] == v]
                for v in ORDER})
    for r in rows:
        r.pop("_law")
    write_csv(results_dir(spec.id) / "data.csv", rows)
    cmp = _vs_gp(rows, "theta")
    stats = {v: {k: mean_ci([r[k] for r in rows if r["variant"] == v]) for k in KEYS + ["evaluations", "wall_s"]}
             for v in ORDER}
    table = md_table(["Configuration", "θ médian", "Δ médiane vs GP", "Runs meilleurs que GP", "p (Wilcoxon)",
                      "θ moyen ± IC95", "IAE", "Énergie", "Chatter", "Évaluations"],
                     [[SHORT[v], f"{cmp[v]['median']:.4f}",
                       "—" if v == "standard" else f"{cmp[v]['delta_pct']:+.1f} %",
                       "—" if v == "standard" else f"{cmp[v]['wins']}/{cmp[v]['n']}",
                       "—" if v == "standard" else f"{cmp[v]['p']:.3g}",
                       fmt_ci(stats[v]["theta"], 4), fmt_ci(stats[v]["iae"]), fmt_ci(stats[v]["energy"]),
                       fmt_ci(stats[v]["chatter"]), fmt_ci(stats[v]["evaluations"], 0)] for v in ORDER])
    best = min(ORDER, key=lambda v: cmp[v]["median"])
    return {"headline": f"meilleur θ médian : {SHORT[best]} ({cmp[best]['median']:.4f}, "
                        f"{cmp[best]['delta_pct'] or 0:+.1f} % vs GP {cmp['standard']['median']:.4f})",
            "verdict": "OK", "stats": stats, "comparison": cmp,
            "markdown": f"Huit configurations, {len(seeds)} graines appariées, conditions de l'article (population "
                        f"{profile['v_pop']}, {profile['v_generations']} générations, arrêt par stagnation). "
                        f"p = test de Wilcoxon apparié bilatéral contre GP (non corrigé ; correction de Holm en "
                        f"F-02). Évaluations = coût total, DE comprise.\n\n{table}",
            "plot": {"kind": "boxes", "title": "Qualité nominale par configuration (une loi par graine)",
                     "groups": [SHORT[v] for v in ORDER], "metrics": KEYS + ["evaluations"],
                     "labels": {**LABELS, "evaluations": "Évaluations de θ"},
                     "data": {k: {SHORT[v]: [r[k] for r in rows if r["variant"] == v] for v in ORDER}
                              for k in KEYS + ["evaluations"]}}}


# ---------------------------------------------------------------------------- B-02
def _grid(budget, n=25):
    return [round(budget * (i + 1) / n) for i in range(n)]


def _at(curve, e):
    best = curve[0][1]
    for ev, c in curve:
        if ev > e:
            break
        best = c
    return best


def _b02_job(args):
    profile, variant, seed, target = args
    budget = profile["budget_evals"]
    r = run(variant, profile, seed, casebase=load_casebase(), budget=budget, target=target)
    grid = _grid(budget)
    traj = [_at(r["curve"], e) for e in grid]
    return {"variant": variant, "seed": seed, "theta_final": _at(r["curve"], budget),
            "evaluations_used": r["evaluations"], "evals_to_target": r.get("evals_to_target"),
            "auc": sum(traj) / len(traj), "trajectory": traj}


def b02(spec, profile, jobs):
    target = theta_star()
    budget = profile["budget_evals"]
    seeds = [GP_SEED0 + i for i in range(profile["v_seeds"])]
    rows = pmap(_b02_job, [(profile, v, s, target) for v in ORDER for s in seeds], jobs)
    write_csv(results_dir(spec.id) / "data.csv", rows)
    grid = _grid(budget)
    cmp = _vs_gp(rows, "theta_final")
    auc = _vs_gp(rows, "auc")
    reach = {v: [r["evals_to_target"] for r in rows if r["variant"] == v] for v in ORDER}
    reached = {v: sum(x is not None for x in reach[v]) for v in ORDER}
    # évaluations jusqu'à la cible : budget + 1 pour un run qui ne l'atteint pas (médiane robuste)
    med_reach = {v: median([x if x is not None else budget + 1 for x in reach[v]]) for v in ORDER}
    table = md_table(["Configuration", "θ final médian", "Δ vs GP", "p (Wilcoxon)", "Aire θ(évaluations) Δ vs GP",
                      "Cible atteinte", "Évaluations médianes jusqu'à la cible"],
                     [[SHORT[v], f"{cmp[v]['median']:.4f}",
                       "—" if v == "standard" else f"{cmp[v]['delta_pct']:+.1f} %",
                       "—" if v == "standard" else f"{cmp[v]['p']:.3g}",
                       "—" if v == "standard" else f"{auc[v]['delta_pct']:+.1f} %",
                       f"{reached[v]}/{len(seeds)}",
                       "> budget" if med_reach[v] > budget else f"{med_reach[v]:.0f}"] for v in ORDER])
    series = {SHORT[v]: {"x": grid, "y": [median([r["trajectory"][i] for r in rows if r["variant"] == v])
                                         for i in range(len(grid))]} for v in ORDER}
    best = min(ORDER, key=lambda v: cmp[v]["median"])
    return {"headline": f"à budget égal ({budget} évaluations) : meilleur {SHORT[best]} θ médian "
                        f"{cmp[best]['median']:.4f} ({cmp[best]['delta_pct'] or 0:+.1f} % vs GP) ; cible θ* = "
                        f"{target:.4f} atteinte par GP {reached['standard']}/{len(seeds)}",
            "verdict": "OK", "comparison": cmp, "auc": auc, "reach": med_reach, "target": target,
            "markdown": f"Budget de {budget} évaluations de θ pour chaque configuration, arrêt par stagnation "
                        f"désactivé ; {len(seeds)} graines appariées. Cible θ* = θ médian de GP en A-01 "
                        f"({target:.4f}). Aire = moyenne du meilleur θ sur la grille d'évaluations (plus bas = "
                        f"convergence plus rapide).\n\n{table}",
            "plot": {"kind": "lines", "panels": [{"title": "θ médian en fonction des évaluations (budget égal)",
                                                  "xlabel": "évaluations de θ", "ylabel": "meilleur θ (médiane)",
                                                  "series": series, "hline": target, "hlabel": "cible θ*"}]}}


# ---------------------------------------------------------------------------- B-03
def b03(spec, profile, jobs):
    rows = read_rows("B-01")
    target = theta_star()
    out = []
    for v in ORDER:
        th = [r["theta"] for r in rows if r["variant"] == v]
        q1, q3 = quantile(th, 0.25), quantile(th, 0.75)
        out.append({"variant": v, "label": SHORT[v], "n": len(th), "median": median(th),
                    "sd": mean_ci(th)["sd"], "iqr": q3 - q1, "p90": quantile(th, 0.9), "worst": max(th),
                    "p_good": sum(t <= target for t in th) / len(th),
                    "stagnation_rate": sum(r["stop_reason"] == "stagnation" for r in rows if r["variant"] == v)
                    / len(th)})
    write_csv(results_dir(spec.id) / "data.csv", out)
    ref = out[0]
    table = md_table(["Configuration", "θ médian", "Écart-type", "Écart interquartile", "90ᵉ centile", "Pire θ",
                      "P(θ ≤ θ*)", "Arrêts par stagnation"],
                     [[o["label"], f"{o['median']:.4f}", f"{o['sd']:.4f}", f"{o['iqr']:.4f}", f"{o['p90']:.4f}",
                       f"{o['worst']:.4f}", f"{100 * o['p_good']:.0f} %", f"{100 * o['stagnation_rate']:.0f} %"]
                      for o in out])
    better = [o["label"] for o in out[1:] if o["iqr"] < ref["iqr"] and o["p90"] < ref["p90"]]
    ecdf = {}
    for v in ORDER:
        th = sorted(r["theta"] for r in rows if r["variant"] == v)
        ecdf[SHORT[v]] = {"x": th, "y": [(i + 1) / len(th) for i in range(len(th))], "step": True}
    return {"headline": f"dispersion plus faible que GP (écart interquartile et 90ᵉ centile) : "
                        f"{', '.join(better) or 'aucune variante'}", "verdict": "OK", "rows": out,
            "markdown": f"Réanalyse des runs de B-01. θ* = {target:.4f}. Une variante est plus fiable si son écart "
                        f"interquartile et son 90ᵉ centile sont tous deux plus bas que ceux de GP.\n\n{table}",
            "plot": {"kind": "lines", "panels": [{"title": "Distribution de θ par configuration (fonction de "
                                                           "répartition empirique)", "xlabel": "θ",
                                                  "ylabel": "part des graines", "series": ecdf, "vline": target,
                                                  "vlabel": "θ*"}]}}


# ---------------------------------------------------------------------------- B-04
HP_GRID = [("memetic", "memetic_period", [2, 5, 10]), ("memetic", "memetic_budget", [30, 60, 120]),
           ("rl", "rl_epsilon", [0.05, 0.15, 0.3]), ("cbl", "cbl_k", [1, 3, 5]),
           ("cbl", "cbl_fraction", [0.25, 0.5, 0.75])]


def _b04_job(args):
    profile, variant, param, value, seed = args
    hp = {param: value} if param else {}
    r = run(variant, profile, seed, casebase=load_casebase(), hp=hp)
    return {"variant": variant, "param": param or "—", "value": value, "seed": seed, "theta": r["theta"],
            "evaluations": r["evaluations"]}


def b04(spec, profile, jobs):
    seeds = [GP_SEED0 + i for i in range(profile["hp_seeds"])]
    items = [(profile, "standard", None, None, s) for s in seeds]
    items += [(profile, v, p, x, s) for v, p, xs in HP_GRID for x in xs for s in seeds]
    rows = pmap(_b04_job, items, jobs)
    write_csv(results_dir(spec.id) / "data.csv", rows)
    gp_med = median([r["theta"] for r in rows if r["variant"] == "standard"])
    trows, panels, robust = [], [], {}
    for v, p, xs in HP_GRID:
        meds = []
        for x in xs:
            th = [r["theta"] for r in rows if r["param"] == p and r["value"] == x]
            ev = [r["evaluations"] for r in rows if r["param"] == p and r["value"] == x]
            meds.append(median(th))
            trows.append([SHORT[v], p, x, f"{median(th):.4f}", f"{100 * (median(th) - gp_med) / gp_med:+.1f} %",
                          f"{median(ev):.0f}"])
        robust[p] = all(m < gp_med for m in meds) or all(m >= gp_med for m in meds)
        panels.append({"title": f"{SHORT[v]} : {p}", "categories": [str(x) for x in xs],
                       "series": {"θ médian": {"values": meds}}, "hline": gp_med, "hlabel": "GP", "ylabel": "θ"})
    stable = [p for p, ok in robust.items() if ok]
    return {"headline": f"conclusion indépendante du réglage pour {len(stable)}/{len(robust)} paramètres "
                        f"({', '.join(stable) or '—'})", "verdict": "OK",
            "markdown": f"Un paramètre varié à la fois autour du réglage nominal (en gras dans le plan), "
                        f"{len(seeds)} graines ; GP standard sur les mêmes graines : θ médian {gp_med:.4f}. "
                        f"« Indépendante du réglage » = la variante reste du même côté de GP pour toutes les "
                        f"valeurs.\n\n" + md_table(["Variante", "Paramètre", "Valeur", "θ médian", "Δ vs GP",
                                                     "Évaluations médianes"], trows),
            "plot": {"kind": "bars", "title": "Sensibilité aux hyperparamètres (θ médian ; tirets : GP)",
                     "panels": panels}}


# ---------------------------------------------------------------------------- B-05
B05_VARIANTS = ["standard", "memetic", "rl", "cbl", "hybrid"]


def _budgets(profile):
    f = profile["budget_evals"] / 3000
    return [max(50, int(round(b * f))) for b in (500, 1000, 2000, 4000)]


def _b05_job(args):
    profile, variant, budget, seed = args
    r = run(variant, profile, seed, casebase=load_casebase(), budget=budget)
    return {"variant": variant, "budget": budget, "seed": seed, "theta": _at(r["curve"], budget)}


def b05(spec, profile, jobs):
    seeds = [GP_SEED0 + i for i in range(profile["hp_seeds"])]
    budgets = _budgets(profile)
    rows = pmap(_b05_job, [(profile, v, b, s) for v in B05_VARIANTS for b in budgets for s in seeds], jobs)
    write_csv(results_dir(spec.id) / "data.csv", rows)
    med = {(v, b): median([r["theta"] for r in rows if r["variant"] == v and r["budget"] == b])
           for v in B05_VARIANTS for b in budgets}
    first = {}
    for v in B05_VARIANTS[1:]:
        first[v] = next((b for b in budgets if med[(v, b)] < med[("standard", b)]), None)
    table = md_table(["Configuration"] + [f"{b} év." for b in budgets],
                     [[SHORT[v]] + [f"{med[(v, b)]:.4f}" for b in budgets] for v in B05_VARIANTS])
    return {"headline": "budget à partir duquel la variante bat GP : " +
                        ", ".join(f"{SHORT[v]} {first[v] if first[v] else 'jamais'}" for v in first),
            "verdict": "OK",
            "markdown": f"θ médian selon le budget d'évaluations ({len(seeds)} graines, arrêt par stagnation "
                        f"désactivé).\n\n{table}",
            "plot": {"kind": "lines", "panels": [{"title": "θ médian selon le budget de calcul",
                                                  "xlabel": "budget (évaluations de θ)", "ylabel": "θ médian",
                                                  "logx": True, "marker": True,
                                                  "series": {SHORT[v]: {"x": budgets,
                                                                        "y": [med[(v, b)] for b in budgets]}
                                                             for v in B05_VARIANTS}}]}}


# ---------------------------------------------------------------------------- B-06
def b06(spec, profile, jobs):
    rows = read_rows("B-01")
    out = []
    for v in ORDER:
        rs = [r for r in rows if r["variant"] == v]
        out.append({"variant": v, "label": SHORT[v], "size": median([r["size"] for r in rs]),
                    "depth": median([r["depth"] for r in rs]), "constants": median([r["constants"] for r in rs]),
                    "theta": median([r["theta"] for r in rs]), "size_max": max(r["size"] for r in rs)})
    write_csv(results_dir(spec.id) / "data.csv", out)
    ref = out[0]
    lean = [o["label"] for o in out[1:] if o["size"] <= ref["size"] and o["theta"] <= ref["theta"]]
    return {"headline": f"taille médiane des lois : GP {ref['size']:.0f} nœuds ; aussi courtes et meilleures : "
                        f"{', '.join(lean) or 'aucune variante'}", "verdict": "OK",
            "markdown": "Réanalyse des lois de B-01 (médianes par configuration).\n\n" +
                        md_table(["Configuration", "Nœuds", "Profondeur", "Constantes", "Nœuds max", "θ médian"],
                                 [[o["label"], f"{o['size']:.0f}", f"{o['depth']:.0f}", f"{o['constants']:.0f}",
                                   f"{o['size_max']:.0f}", f"{o['theta']:.4f}"] for o in out]),
            "plot": {"kind": "boxes", "title": "Complexité des lois par configuration",
                     "groups": [SHORT[v] for v in ORDER], "metrics": ["size", "depth", "constants"],
                     "labels": {"size": "Nœuds", "depth": "Profondeur", "constants": "Constantes"},
                     "data": {k: {SHORT[v]: [r[k] for r in rows if r["variant"] == v] for v in ORDER}
                              for k in ("size", "depth", "constants")}}}
