"""Axe F — coût (F-01), comparaison statistique avec GP (F-02) et choix de la solution (F-03)."""
from .common import md_table, read_json, results_dir, write_csv
from .tests_qualite import read_rows
from .variants import ORDER, SHORT, TIME_PER_EVAL, cliffs_delta, holm, median, wilcoxon

ALPHA = 0.05
WEIGHTS = {"qualité": 0.30, "ré-optimisation": 0.25, "fiabilité": 0.15, "robustesse": 0.15, "coût": 0.15}
MAX_COST_RATIO = 2.0


# ---------------------------------------------------------------------------- F-01
def f01(spec, profile, jobs):
    rows = read_rows("B-01")
    out = []
    for v in ORDER:
        rs = [r for r in rows if r["variant"] == v]
        ev = median([r["evaluations"] for r in rs])
        out.append({"variant": v, "label": SHORT[v], "evaluations": ev, "cvm_time_s": ev * TIME_PER_EVAL,
                    "wall_s": median([r["wall_s"] for r in rs]),
                    "de_share": median([(r["local_search_evaluations"] or 0) / r["evaluations"] for r in rs]),
                    "generations": median([r["generations"] for r in rs])})
    base = out[0]
    for o in out:
        o["cost_ratio"] = o["evaluations"] / base["evaluations"]
    write_csv(results_dir(spec.id) / "data.csv", out)
    over = [o["label"] for o in out if o["cost_ratio"] > MAX_COST_RATIO]
    return {"headline": f"coût médian GP {base['evaluations']:.0f} évaluations ({base['cvm_time_s']:.1f} s CVM) ; "
                        f"au-delà de ×{MAX_COST_RATIO:.0f} : {', '.join(over) or 'aucune variante'}",
            "verdict": "OK", "cost_ratio": {o["variant"]: o["cost_ratio"] for o in out},
            "markdown": f"Réanalyse de B-01 (médianes). Temps CVM simulé = évaluations × {TIME_PER_EVAL} s "
                        f"(25 MI sur 2 000 MIPS) ; temps réel mesuré sur cette machine.\n\n"
                        + md_table(["Configuration", "Évaluations", "Rapport à GP", "Temps CVM (s)", "Temps réel (s)",
                                    "Part DE", "Générations"],
                                   [[o["label"], f"{o['evaluations']:.0f}", f"×{o['cost_ratio']:.2f}",
                                     f"{o['cvm_time_s']:.1f}", f"{o['wall_s']:.2f}", f"{100 * o['de_share']:.0f} %",
                                     f"{o['generations']:.0f}"] for o in out]),
            "plot": {"kind": "bars", "title": "Coût de calcul par configuration (médianes)",
                     "panels": [{"title": "Évaluations de θ", "categories": [o["label"] for o in out],
                                 "ylabel": "évaluations", "hline": base["evaluations"] * MAX_COST_RATIO,
                                 "hlabel": f"×{MAX_COST_RATIO:.0f} GP",
                                 "series": {"évaluations": {"values": [o["evaluations"] for o in out]}}}]}}


# ---------------------------------------------------------------------------- F-02
def _paired(rows, key, by, flt=None):
    flt = flt or {}
    d = {}
    for r in rows:
        if all(r.get(k) == v for k, v in flt.items()) and r.get(key) is not None:
            d.setdefault(r["variant"], {})[r[by]] = r[key]
    return d


CRITERIA = [("θ nominal", "B-01", "theta", "seed", None),
            ("θ à budget égal", "B-02", "theta_final", "seed", None),
            ("IAE sous bruit 0,1", "C-01", "iae", "seed", {"noise": 0.1}),
            ("Ré-optimisation (IAE total)", "D-04", "iae_total", "run", None)]


def f02(spec, profile, jobs):
    tests, out = {}, []
    for name, tid, key, by, flt in CRITERIA:
        d = _paired(read_rows(tid), key, by, flt)
        ref = d.get("standard", {})
        for v in ORDER[1:]:
            mine = d.get(v, {})
            common = sorted(set(ref) & set(mine))
            x, y = [mine[s] for s in common], [ref[s] for s in common]
            _, p = wilcoxon(x, y)
            tests[(name, v)] = p
            out.append({"criterion": name, "variant": v, "label": SHORT[v], "n": len(common), "median": median(x),
                        "median_gp": median(y), "p": p, "cliff_delta": cliffs_delta(x, y)})
    adj = holm(tests)
    for o in out:
        o["p_holm"] = adj[(o["criterion"], o["variant"])]
        better = o["median"] is not None and o["median_gp"] is not None and o["median"] < o["median_gp"]
        o["verdict"] = ("meilleure" if better else "moins bonne") if o["p_holm"] < ALPHA else "équivalente"
    write_csv(results_dir(spec.id) / "data.csv", out)
    names = [c[0] for c in CRITERIA]
    cell = {(o["criterion"], o["variant"]): o for o in out}
    trows = [[SHORT[v]] + [f"{cell[(n, v)]['verdict']} (p = {cell[(n, v)]['p_holm']:.2g}, "
                           f"δ = {cell[(n, v)]['cliff_delta']:+.2f})" for n in names] for v in ORDER[1:]]
    wins = {v: sum(cell[(n, v)]["verdict"] == "meilleure" for n in names) for v in ORDER[1:]}
    top = max(wins, key=wins.get)
    return {"headline": f"critères où la variante bat GP (Holm, α = {ALPHA}) : " +
                        ", ".join(f"{SHORT[v]} {wins[v]}/{len(names)}" for v in ORDER[1:]),
            "verdict": "OK", "verdicts": {f"{o['criterion']} | {o['variant']}": o["verdict"] for o in out},
            "best": top,
            "markdown": f"Wilcoxon apparié bilatéral (par graine ou par run) de chaque variante contre GP, correction "
                        f"de Holm sur les {len(tests)} comparaisons, δ de Cliff (> 0 : la variante a plus souvent la "
                        f"plus petite valeur ; |δ| ≥ 0,33 effet moyen, ≥ 0,47 grand). Tous les critères sont des coûts "
                        f"(plus bas = meilleur).\n\n" + md_table(["Configuration"] + names, trows),
            "plot": {"kind": "heat", "title": "δ de Cliff contre GP (vert : variante meilleure ; * : p de Holm < 0,05)",
                     "rows": [SHORT[v] for v in ORDER[1:]], "cols": names,
                     "values": [[cell[(n, v)]["cliff_delta"] for n in names] for v in ORDER[1:]],
                     "marks": [[cell[(n, v)]["p_holm"] < ALPHA for n in names] for v in ORDER[1:]]}}


# ---------------------------------------------------------------------------- F-03
def _norm(vals, higher_better=True):
    xs = [x for x in vals.values() if x is not None]
    lo, hi = min(xs), max(xs)
    out = {}
    for k, x in vals.items():
        if x is None:
            out[k] = 0.0
        elif hi == lo:
            out[k] = 1.0
        else:
            s = (x - lo) / (hi - lo)
            out[k] = s if higher_better else 1 - s
    return out


def f03(spec, profile, jobs):
    s = lambda tid: read_json(results_dir(tid) / "summary.json")
    b01, b02, b03, c01, c05 = s("B-01"), s("B-02"), s("B-03"), s("C-01"), s("C-05")
    d04, e01, f01_, f02_ = s("D-04"), s("E-01"), s("F-01"), s("F-02")
    raw = {
        "qualité": {v: -(b01["comparison"][v]["delta_pct"] or 0) - (b02["comparison"][v]["delta_pct"] or 0)
                    for v in ORDER},
        "fiabilité": {r["variant"]: -r["iqr"] for r in b03["rows"]},
        "robustesse": {v: -c01["ratio"][v] + c05["stable_share"][v] for v in ORDER},
        "ré-optimisation": {v: -d04["summary"][v]["iae"] for v in ORDER},
        "coût": {v: -f01_["cost_ratio"][v] for v in ORDER},
    }
    norm = {c: _norm(raw[c]) for c in raw}
    score = {v: sum(WEIGHTS[c] * norm[c][v] for c in WEIGHTS) for v in ORDER}
    verd = f02_["verdicts"]
    adm, why = {}, {}
    for v in ORDER:
        reasons = []
        if e01["exact"][v] < 1:
            reasons.append("reprise non exacte (E-01)")
        if c05["stable_share"][v] < c05["stable_share"]["standard"] - 0.05:
            reasons.append("moins de lois stables (C-05)")
        if f01_["cost_ratio"][v] > MAX_COST_RATIO:
            reasons.append(f"coût > ×{MAX_COST_RATIO:.0f} (F-01)")
        if v != "standard":
            if verd.get(f"IAE sous bruit 0,1 | {v}") == "moins bonne":
                reasons.append("moins robuste au bruit (F-02)")
            if not any(verd.get(f"{c} | {v}") == "meilleure"
                       for c in ("θ nominal", "θ à budget égal", "Ré-optimisation (IAE total)")):
                reasons.append("aucun gain significatif (F-02)")
        adm[v] = not reasons
        why[v] = "; ".join(reasons) or "admissible"
    cands = [v for v in ORDER[1:] if adm[v]]
    chosen = max(cands, key=score.get) if cands else "standard"
    rows = [{"variant": v, "label": SHORT[v], **{f"score_{c}": round(norm[c][v], 3) for c in WEIGHTS},
             "score": round(score[v], 3), "admissible": adm[v], "reason": why[v]} for v in ORDER]
    write_csv(results_dir(spec.id) / "data.csv", rows)
    ranking = sorted(ORDER, key=lambda v: -score[v])
    just = (f"{SHORT[chosen]} obtient le meilleur score parmi les variantes admissibles ({score[chosen]:.2f})."
            if chosen != "standard" else
            "Aucune variante n'est admissible : GP standard est conservé (les enrichissements ne justifient pas "
            "leur coût ou leur risque dans ces conditions).")
    return {"headline": f"solution retenue : {SHORT[chosen]} — {just}", "verdict": "DÉCISION",
            "chosen": chosen, "scores": score, "admissible": adm,
            "markdown": "Score de chaque critère normalisé entre 0 (moins bonne configuration) et 1 (meilleure), "
                        "puis pondéré : " + ", ".join(f"{c} {w:.2f}" for c, w in WEIGHTS.items()) +
                        f". Admissible : reprise exacte (E-01), part de lois stables au moins celle de GP − 5 points "
                        f"(C-05), coût ≤ ×{MAX_COST_RATIO:.0f} GP (F-01), pas moins robuste au bruit et au moins un "
                        f"gain significatif (F-02). La solution retenue est la variante admissible de meilleur score, "
                        f"GP standard sinon.\n\n"
                        + md_table(["Configuration"] + list(WEIGHTS) + ["Score", "Admissible / motif"],
                                   [[SHORT[v]] + [f"{norm[c][v]:.2f}" for c in WEIGHTS] + [f"{score[v]:.3f}", why[v]]
                                    for v in ranking]) + f"\n\n**Décision** : {just}",
            "plot": {"kind": "bars", "title": "Score multicritère pondéré (hachuré : non admissible)",
                     "panels": [{"title": "", "categories": [SHORT[v] for v in ranking], "ylabel": "score",
                                 "hatch": [not adm[v] for v in ranking],
                                 "series": {"score": {"values": [score[v] for v in ranking]}}}]}}
