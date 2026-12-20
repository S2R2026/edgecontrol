"""Tests du domaine GP : performance des lois de commande (cas normal et panne de CVM en exploitation).

GP-01 produit une loi GP et une loi PID-DE par graine (laws.json) ; GP-02, GP-04, GP-05 et GP-10 réutilisent
ces lois, plus les trois lois publiées dans l'article (PID, PID-DE, loi GP (21)).
"""
from .common import (ARTICLE_LAWS, METHODS, fmt_ci, gp_config, law_from, md_table, mean_ci, pmap,
                     read_json, results_dir, run_gp, run_pid_de, scenario_metrics_for, theta, write_csv,
                     write_json)

GP_SEED0 = 43          # graine de l'article pour le premier run
SCENARIO_S = 25.0      # durée des scénarios avec événement : laisse le temps de revenir dans la bande des 5 %
NOMINAL_KEYS = ["theta", "iae", "ise", "overshoot", "settling", "steady_error", "energy", "peak_sigma", "chatter"]


# ---------------------------------------------------------------------------- utilitaires
def _laws(include_article=True):
    """[(groupe, étiquette, loi)] : une loi par graine pour GP et PID-DE, plus les lois publiées."""
    data = read_json(results_dir("GP-01") / "laws.json")
    out = [(m, f"{m} graine {x['seed']}", x["law"]) for m in METHODS for x in data[m]]
    if include_article:
        out += [(name, name, tree.to_dict()) for name, tree in ARTICLE_LAWS.items()]
    return out


def _groups(include_article=True):
    return METHODS + (list(ARTICLE_LAWS) if include_article else [])


def _summarize(rows, keys, by=("group",)):
    """{clé de regroupement: {indicateur: mean_ci}}."""
    buckets = {}
    for r in rows:
        buckets.setdefault(tuple(r[b] for b in by), []).append(r)
    return {" | ".join(map(str, k)): {m: mean_ci([r.get(m) for r in rs]) for m in keys}
            for k, rs in buckets.items()}


# ---------------------------------------------------------------------------- GP-01
def _n1_gp_job(args):
    profile, seed = args
    return {"seed": seed, **run_gp(gp_config(profile, seed))}


def _n1_de_job(args):
    profile, seed = args
    return {"seed": seed, **run_pid_de(profile, seed)}


def _nominal_row(group, label, law_dict):
    tree = law_from(law_dict)
    m, _ = scenario_metrics_for(tree, {"duration": 10.0})
    return {"group": group, "law": label, "theta": theta(tree), **{k: m.get(k) for k in NOMINAL_KEYS if k != "theta"},
            "rise_time": m.get("rise_time"), "diverged": m["diverged"], "expression": str(tree)}


def _n1_row_job(args):
    return _nominal_row(*args)


def gp_n1(spec, profile, jobs):
    seeds = [GP_SEED0 + i for i in range(profile["gp_seeds"])]
    gp = pmap(_n1_gp_job, [(profile, s) for s in seeds], jobs)
    de = pmap(_n1_de_job, [(profile, s) for s in seeds], jobs)
    write_json(results_dir(spec.id) / "laws.json", {"GP": gp, "PID-DE": de})
    items = [("GP", f"GP graine {x['seed']}", x["law"]) for x in gp] + \
            [("PID-DE", f"PID-DE graine {x['seed']}", x["law"]) for x in de] + \
            [(name, name, tree.to_dict()) for name, tree in ARTICLE_LAWS.items()]
    rows = pmap(_n1_row_job, items, jobs)
    for r, src in zip(rows, gp + de + [None] * len(ARTICLE_LAWS)):
        if src:
            r["generations"], r["stop_reason"] = src["generations"], src["stop_reason"]
    write_csv(results_dir(spec.id) / "data.csv", rows)
    stats = _summarize(rows, NOMINAL_KEYS)
    law_by_label = {lab: law for _, lab, law in items}
    best = {}
    for m in METHODS:
        rs = sorted((r for r in rows if r["group"] == m), key=lambda r: r["theta"])
        med = rs[len(rs) // 2]                      # loi de θ médian : représentative de la méthode
        best[m] = {"label": med["law"], "law": law_by_label[med["law"]], "expression": med["expression"],
                   "theta": med["theta"]}
    labels = {"theta": "θ", "iae": "IAE", "overshoot": "Dépassement (%)", "settling": "Temps de réponse (s)",
              "steady_error": "Erreur finale", "energy": "Énergie ∫σ²", "chatter": "Chatter"}
    table = md_table(["Loi"] + list(labels.values()),
                     [[g] + [fmt_ci(stats[g][k], 4 if k in ("theta", "steady_error") else 2) for k in labels]
                      for g in _groups()])
    g, d = stats["GP"]["theta"], stats["PID-DE"]["theta"]
    return {
        "headline": f"θ GP {fmt_ci(g, 4)} contre PID-DE {fmt_ci(d, 4)} ({profile['gp_seeds']} graines)",
        "verdict": "OK", "stats": stats, "median_laws": best, "labels": labels,
        "markdown": f"Moyenne ± IC95 sur {profile['gp_seeds']} graines (les lois de l'article sont uniques : IC = 0).\n\n"
                    f"{table}\n\nLoi GP médiane : `{best['GP']['expression']}`\n\n"
                    f"Loi PID-DE médiane : `{best['PID-DE']['expression']}`",
        "plot": {"kind": "gp_n1", "rows": rows,
                 "median_laws": {m: best[m]["law"] for m in METHODS}},
    }


# ---------------------------------------------------------------------------- GP-02
def gp_n2(spec, profile, jobs):
    data = read_json(results_dir("GP-01") / "laws.json")["GP"]
    hist = [x["history"] for x in data]
    length = max(len(h) for h in hist)
    padded = [h + [h[-1]] * (length - len(h)) for h in hist]          # après l'arrêt, θ ne bouge plus
    curve = [mean_ci([h[g] for h in padded]) for g in range(length)]
    rows = [{"seed": x["seed"], "generations": x["generations"], "stop_reason": x["stop_reason"],
             "theta_final": x["theta"], "evaluations": x["evaluations_useful"]} for x in data]
    write_csv(results_dir(spec.id) / "data.csv", rows)
    reasons = {}
    for r in rows:
        key = r["stop_reason"].split(" (")[0]
        reasons[key] = reasons.get(key, 0) + 1
    gens = mean_ci([r["generations"] for r in rows])
    return {
        "headline": f"arrêt après {fmt_ci(gens, 1)} générations sur {profile['gp_generations']} prévues ; "
                    + ", ".join(f"{k} : {v}" for k, v in reasons.items()),
        "verdict": "OK", "curve": curve, "generations": gens, "stop_reasons": reasons,
        "markdown": md_table(["Raison d'arrêt", "Runs"], [[k, v] for k, v in reasons.items()])
                    + f"\n\nGénérations effectuées : {fmt_ci(gens, 1)} (maximum {profile['gp_generations']}).",
        "plot": {"kind": "gp_n2", "curve": curve, "histories": hist},
    }


# ---------------------------------------------------------------------------- GP-04
NOISE_LEVELS = [0.0, 0.02, 0.05, 0.1]
N3_KEYS = ["iae", "energy", "chatter", "steady_error"]


def _n3_job(args):
    group, label, law, noise, seed = args
    m, _ = scenario_metrics_for(law_from(law), {"duration": 10.0, "noise": noise}, seed=seed)
    return {"group": group, "law": label, "noise": noise, "noise_seed": seed,
            **{k: m.get(k) for k in N3_KEYS}, "diverged": m["diverged"]}


def gp_n3(spec, profile, jobs):
    jobs_list = [(g, lab, law, n, s) for g, lab, law in _laws() for n in NOISE_LEVELS
                 for s in range(profile["noise_seeds"] if n > 0 else 1)]
    rows = pmap(_n3_job, jobs_list, jobs)
    write_csv(results_dir(spec.id) / "data.csv", rows)
    stats = _summarize(rows, N3_KEYS, by=("group", "noise"))
    table = md_table(["Loi", "Bruit"] + N3_KEYS,
                     [[g, n] + [fmt_ci(stats[f"{g} | {n}"][k], 3) for k in N3_KEYS]
                      for g in _groups() for n in NOISE_LEVELS])
    gp_c, de_c = stats["GP | 0.1"]["chatter"], stats["PID-DE | 0.1"]["chatter"]
    return {"headline": f"chatter à bruit 0,1 : GP {fmt_ci(gp_c, 1)}, PID-DE {fmt_ci(de_c, 1)}",
            "verdict": "OK", "stats": stats, "markdown": table,
            "plot": {"kind": "by_level", "stats": stats, "levels": NOISE_LEVELS, "groups": _groups(),
                     "metrics": N3_KEYS, "xlabel": "Écart-type du bruit de mesure"}}


# ---------------------------------------------------------------------------- GP-05
DIST_AMPLITUDES = [0.2, 0.5, 1.0]
N4_KEYS = ["recovery_time", "peak_deviation", "iae_after"]


def _n4_job(args):
    group, label, law, amp = args
    m, _ = scenario_metrics_for(law_from(law), {"duration": SCENARIO_S, "disturbances": [{"t": 10.0, "amplitude": amp}]})
    return {"group": group, "law": label, "amplitude": amp, **{k: m.get(k) for k in N4_KEYS}, "diverged": m["diverged"]}


def gp_n4(spec, profile, jobs):
    rows = pmap(_n4_job, [(g, lab, law, a) for g, lab, law in _laws() for a in DIST_AMPLITUDES], jobs)
    write_csv(results_dir(spec.id) / "data.csv", rows)
    stats = _summarize(rows, N4_KEYS, by=("group", "amplitude"))
    table = md_table(["Loi", "Choc"] + N4_KEYS,
                     [[g, a] + [fmt_ci(stats[f"{g} | {a}"][k], 3) for k in N4_KEYS]
                      for g in _groups() for a in DIST_AMPLITUDES])
    return {"headline": f"choc 0,5 à t = 10 s : récupération GP {fmt_ci(stats['GP | 0.5']['recovery_time'])} s, "
                        f"PID-DE {fmt_ci(stats['PID-DE | 0.5']['recovery_time'])} s",
            "verdict": "OK", "stats": stats, "markdown": table,
            "plot": {"kind": "by_level", "stats": stats, "levels": DIST_AMPLITUDES, "groups": _groups(),
                     "metrics": N4_KEYS, "xlabel": "Amplitude du choc sur la position"}}


# ---------------------------------------------------------------------------- GP-03
VARIANTS = {
    "roulette": {},
    "tournoi": {"selection": "tournament"},
    "roulette + ∫e, de/dt": {"pid_terms": True},
    "tournoi + ∫e, de/dt": {"selection": "tournament", "pid_terms": True},
}
N5_KEYS = ["theta", "steady_error", "iae", "energy"]


def _n5_job(args):
    profile, seed, variant = args
    opts = dict(VARIANTS[variant])
    pid_terms = opts.pop("pid_terms", False)
    res = run_gp(gp_config(profile, seed, **opts), pid_terms=pid_terms)
    m, _ = scenario_metrics_for(law_from(res["law"]), {"duration": 10.0})
    return {"group": variant, "seed": seed, "theta": res["theta"], "steady_error": m.get("steady_error"),
            "iae": m.get("iae"), "energy": m.get("energy"), "generations": res["generations"],
            "expression": res["law_text"]}


def gp_n5(spec, profile, jobs):
    seeds = [GP_SEED0 + i for i in range(profile["gp_seeds"])]
    rows = pmap(_n5_job, [(profile, s, v) for v in VARIANTS for s in seeds], jobs)
    write_csv(results_dir(spec.id) / "data.csv", rows)
    stats = _summarize(rows, N5_KEYS)
    table = md_table(["Variante"] + N5_KEYS, [[v] + [fmt_ci(stats[v][k], 4) for k in N5_KEYS] for v in VARIANTS])
    best = min(VARIANTS, key=lambda v: stats[v]["theta"]["mean"])
    return {"headline": f"meilleure variante : {best} (θ {fmt_ci(stats[best]['theta'], 4)}, "
                        f"erreur finale {fmt_ci(stats[best]['steady_error'], 4)})",
            "verdict": "OK", "stats": stats, "markdown": table,
            "plot": {"kind": "bars", "stats": stats, "groups": list(VARIANTS), "metrics": N5_KEYS}}


# ---------------------------------------------------------------------------- GP-10
OUTAGE_STARTS = {"transitoire": 1.0, "régime établi": 10.0}
OUTAGE_DURATIONS = [0.5, 1.0, 2.0, 5.0]
OUTAGE_MODES = {"hold": "dernière commande maintenue", "zero": "σ = 0"}
F1_KEYS = ["failure_drift", "recovery_time", "iae_after"]


def _f1_job(args):
    group, label, law, phase, dur, mode = args
    sc = {"duration": SCENARIO_S, "failures": [{"t": OUTAGE_STARTS[phase], "duration": dur}], "fail_mode": mode}
    m, _ = scenario_metrics_for(law_from(law), sc)
    return {"group": group, "law": label, "phase": phase, "duration": dur, "mode": mode,
            **{k: m.get(k) for k in F1_KEYS}, "diverged": m["diverged"]}


def gp_f1(spec, profile, jobs):
    items = [(g, lab, law, ph, d, mo) for g, lab, law in _laws() for ph in OUTAGE_STARTS
             for d in OUTAGE_DURATIONS for mo in OUTAGE_MODES]
    rows = pmap(_f1_job, items, jobs)
    write_csv(results_dir(spec.id) / "data.csv", rows)
    stats = _summarize(rows, F1_KEYS + ["diverged"], by=("group", "phase", "mode", "duration"))
    table = md_table(["Loi", "Phase", "Mode", "Durée (s)"] + F1_KEYS,
                     [[g, ph, mo, d] + [fmt_ci(stats[f"{g} | {ph} | {mo} | {d}"][k], 3) for k in F1_KEYS]
                      for g in _groups() for ph in OUTAGE_STARTS for mo in OUTAGE_MODES for d in OUTAGE_DURATIONS])
    k = "régime établi | hold | 5.0"
    return {"headline": f"panne de 5 s en régime établi (maintien) : dérive GP {fmt_ci(stats['GP | ' + k]['failure_drift'], 3)}, "
                        f"PID-DE {fmt_ci(stats['PID-DE | ' + k]['failure_drift'], 3)}",
            "verdict": "OK", "stats": stats, "markdown": table,
            "plot": {"kind": "gp_f1", "stats": stats, "groups": _groups(), "phases": list(OUTAGE_STARTS),
                     "modes": list(OUTAGE_MODES), "durations": OUTAGE_DURATIONS,
                     "example_laws": {g: law for g, _, law in _laws() if g in ARTICLE_LAWS}}}
