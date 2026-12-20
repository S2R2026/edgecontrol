"""Axe D — ré-optimisation en ligne de la loi après un changement du procédé (section 4.1 de l'article).

Scénario : le procédé nominal (m = 1, k = 2, c = 0,3) devient k = 4. La loi en place est la loi GP standard
apprise sur le procédé nominal (run r : graine 43 + r) ; la population finale de ce run est celle stockée
en SVM. Démarrages comparés :
  froid       — population aléatoire ;
  population  — population stockée en SVM, complétée par des arbres aléatoires (article) ;
  cas (CBL)   — lois des k cas les plus proches de la base (A-03 + historique du plant lui-même).
La ré-optimisation utilise la graine 1043 + r (distincte de l'apprentissage initial).
"""
import random

from app.modules.gp import CaseBase
from app.modules.plants import dynamics as dyn

from .common import PLANT, md_table, pmap, read_json, results_dir, write_csv
from .tests_qualite import _at
from .tests_robustesse import long_term_ok
from .variants import (GP_SEED0, ORDER, SHORT, TIME_PER_EVAL, build, law_from, load_casebase, median, plant_eval,
                       run, wilcoxon)

NEW = {"m": 1.0, "k": 4.0, "c": 0.3}
REOPT_SEED0 = 1043
BASES = ["standard", "memetic", "rl", "memetic_rl"]
WITH_C = {"standard": "cbl", "memetic": "memetic_cbl", "rl": "cbl_rl", "memetic_rl": "hybrid"}
INITS = ["froid", "population", "cas"]


def old_run(profile, r):
    """Loi en place et population stockée : GP standard sur le procédé nominal, graine 43 + r."""
    eng, _, _ = build("standard", profile, GP_SEED0 + r)
    eng.initialize()
    while not eng.done:
        eng.step()
    return eng


def stored_population(old_eng, profile):
    """Population stockée en SVM, réutilisée pour moitié : le reste est complété par des arbres aléatoires."""
    return list(old_eng.population[: profile["v_pop"] // 2])


def history_base(old_eng, with_a03=True):
    """Base de cas : A-03 (autres plants) + historique du plant (sa loi et sa population d'avant le changement)."""
    cb = load_casebase() if with_a03 else CaseBase()
    cb.add_from_engine("mass_spring", PLANT["params"], old_eng, keep=10, label="plant (historique)")
    return cb


def config_for(base, init):
    variant = WITH_C[base] if init == "cas" else base
    return variant, f"{SHORT[variant]} ({init})"


def reopt(profile, r, base, init, old_eng, cb, budget=None, params=NEW):
    variant, label = config_for(base, init)
    extra = stored_population(old_eng, profile) if init == "population" else []
    return variant, label, run(variant, profile, REOPT_SEED0 + r, params=params, casebase=cb if init == "cas" else None,
                               extra_seeds=extra, budget=budget)


# ---------------------------------------------------------------------------- D-01
def _d01_job(args):
    profile, r = args
    old = old_run(profile, r)
    cb = history_base(old)
    old_theta = plant_eval("mass_spring", NEW)[1](old.best)
    out = []
    for base in BASES:
        for init in INITS:
            variant, label, res = reopt(profile, r, base, init, old, cb, budget=profile["budget_evals"])
            out.append({"run": r, "base": base, "init": init, "variant": variant, "config": label,
                        "old_theta": old_theta, "theta_early": _at(res["curve"], profile["budget_evals"] // 4),
                        "theta_final": _at(res["curve"], profile["budget_evals"]), "curve": res["curve"]})
    return out


def _evals_to(curve, target):
    return next((e for e, c in curve if c <= target), None)


def d01(spec, profile, jobs):
    runs = profile["reopt_runs"]
    rows = [x for xs in pmap(_d01_job, [(profile, r) for r in range(runs)], jobs) for x in xs]
    target = median([r["theta_final"] for r in rows if r["config"] == "GP (froid)"])
    budget = profile["budget_evals"]
    for r in rows:
        r["evals_to_target"] = _evals_to(r["curve"], target)
    write_csv(results_dir(spec.id) / "data.csv", [{k: v for k, v in r.items() if k != "curve"} for r in rows])
    configs = [config_for(b, i)[1] for b in BASES for i in INITS]
    cold = {r["run"]: r for r in rows if r["config"] == "GP (froid)"}
    trows, res = [], {}
    for c in configs:
        rs = [r for r in rows if r["config"] == c]
        reach = [r["evals_to_target"] if r["evals_to_target"] is not None else budget + 1 for r in rs]
        p = wilcoxon([r["theta_final"] for r in rs], [cold[r["run"]]["theta_final"] for r in rs])[1] \
            if c != "GP (froid)" else None
        res[c] = {"early": median([r["theta_early"] for r in rs]), "final": median([r["theta_final"] for r in rs]),
                  "reach": median(reach), "reached": sum(r["evals_to_target"] is not None for r in rs), "p": p}
        trows.append([c, f"{res[c]['early']:.4f}", f"{res[c]['final']:.4f}", "—" if p is None else f"{p:.3g}",
                      f"{res[c]['reached']}/{len(rs)}",
                      "> budget" if res[c]["reach"] > budget else f"{res[c]['reach']:.0f}"])
    ref = res["GP (froid)"]["reach"]
    best = min(configs, key=lambda c: (res[c]["reach"], res[c]["final"]))
    gain = 100 * (ref - res[best]["reach"]) / ref if ref else 0
    old_t = median([r["old_theta"] for r in rows])
    series = {c: {"x": [round(budget * (i + 1) / 25) for i in range(25)],
                  "y": [median([_at(r["curve"], round(budget * (i + 1) / 25)) for r in rows if r["config"] == c])
                        for i in range(25)]} for c in configs if c.split(" (")[0] in ("GP", "GP-C", "GP-M", "GP-MC",
                                                                                     "GP-MCR", "GP-MR")}
    return {"headline": f"plus rapide jusqu'à la cible : {best}, {res[best]['reach']:.0f} évaluations contre "
                        f"{ref:.0f} pour GP à froid ({gain:+.0f} %)", "verdict": "OK", "results": res,
            "target": target, "old_theta": old_t,
            "markdown": f"Procédé k : 2 → 4. Ancienne loi sur le nouveau procédé : θ médian {old_t:.4f}. Budget égal "
                        f"de {budget} évaluations, {runs} runs appariés. Cible = θ final médian de GP à froid "
                        f"({target:.4f}). θ précoce = après {budget // 4} évaluations. p = Wilcoxon apparié du θ "
                        f"final contre GP à froid.\n\n"
                        + md_table(["Configuration (démarrage)", "θ précoce", "θ final", "p", "Cible atteinte",
                                    "Évaluations jusqu'à la cible"], trows),
            "plot": {"kind": "lines", "panels": [{"title": "Ré-optimisation après k : 2 → 4 (médianes)",
                                                  "xlabel": "évaluations de θ", "ylabel": "meilleur θ",
                                                  "series": series, "hline": target, "hlabel": "cible"}]}}


# ---------------------------------------------------------------------------- D-02
K_FACTORS = [1.1, 1.5, 2.0, 3.0]


def _d02_job(args):
    profile, r, f = args
    params = {**PLANT["params"], "k": PLANT["params"]["k"] * f}
    cb = load_casebase()
    out = []
    for variant in ("standard", "cbl"):
        res = run(variant, profile, REOPT_SEED0 + r, params=params, casebase=cb if variant == "cbl" else None,
                  budget=profile["budget_evals"])
        out.append({"run": r, "k_factor": f, "variant": variant, "theta_final": _at(res["curve"], profile["budget_evals"]),
                    "case_distance": res["case_distance"], "curve": res["curve"]})
    return out


def d02(spec, profile, jobs):
    runs = profile["reopt_runs"]
    rows = [x for xs in pmap(_d02_job, [(profile, r, f) for f in K_FACTORS for r in range(runs)], jobs) for x in xs]
    budget = profile["budget_evals"]
    trows, ratio, sig = [], {}, {}
    for f in K_FACTORS:
        gp = sorted((r for r in rows if r["k_factor"] == f and r["variant"] == "standard"), key=lambda r: r["run"])
        c = sorted((r for r in rows if r["k_factor"] == f and r["variant"] == "cbl"), key=lambda r: r["run"])
        target = median([r["theta_final"] for r in gp])
        for r in gp + c:
            r["evals_to_target"] = _evals_to(r["curve"], target)
        reach = lambda rs: median([r["evals_to_target"] if r["evals_to_target"] is not None else budget + 1 for r in rs])
        p = wilcoxon([r["theta_final"] for r in c], [r["theta_final"] for r in gp])[1]
        ratio[f] = median([r["theta_final"] for r in c]) / target
        sig[f] = p < 0.05
        trows.append([f"k × {f}", f"{median([r['case_distance'] for r in c]):.3f}", f"{target:.4f}",
                      f"{median([r['theta_final'] for r in c]):.4f}", f"{ratio[f]:.3f}", f"{p:.3g}",
                      f"{reach(gp):.0f}", f"{reach(c):.0f}"])
    write_csv(results_dir(spec.id) / "data.csv", [{k: v for k, v in r.items() if k != "curve"} for r in rows])
    negative = [f for f in K_FACTORS if ratio[f] > 1 and sig[f]]
    useless = next((f for f in K_FACTORS if ratio[f] >= 1), None)
    return {"headline": f"transfert négatif significatif : {'k × ' + ', '.join(map(str, negative)) if negative else 'aucun'}"
                        f" ; C n'apporte plus rien à partir de {'k × ' + str(useless) if useless else 'jamais (dans la plage)'}",
            "verdict": "OK" if not negative else "À DISCUTER", "ratio": ratio,
            "markdown": f"Procédé cible k = 2 × f ; base de cas A-03 seule (sans l'historique du plant). Budget "
                        f"égal de {budget} évaluations, {runs} runs. Rapport = θ final médian GP-C / GP. Transfert "
                        f"négatif = rapport > 1 avec p < 0,05.\n\n"
                        + md_table(["Procédé cible", "Distance du cas le plus proche", "θ GP", "θ GP-C", "Rapport",
                                    "p", "Év. jusqu'à la cible GP", "Év. GP-C"], trows),
            "plot": {"kind": "lines", "panels": [{"title": "Effet de la proximité des cas (θ GP-C / θ GP)",
                                                  "xlabel": "distance du cas le plus proche", "ylabel": "rapport",
                                                  "marker": True, "hline": 1.0, "hlabel": "GP",
                                                  "series": {"GP-C / GP": {
                                                      "x": [median([r["case_distance"] for r in rows
                                                                    if r["k_factor"] == f and r["variant"] == "cbl"])
                                                            for f in K_FACTORS],
                                                      "y": [ratio[f] for f in K_FACTORS]}}}]}}


# ---------------------------------------------------------------------------- D-03
def _sizes(n):
    return sorted({s for s in (0, 1, 3, 5, 10, 20) if s <= n} | {n})


def _d03_job(args):
    profile, r, size = args
    full = load_casebase()
    order = list(range(len(full)))
    random.Random(99).shuffle(order)
    cb = CaseBase([full.cases[i] for i in order[:size]])
    variant = "cbl" if size else "standard"
    res = run(variant, profile, REOPT_SEED0 + r, params=NEW, casebase=cb, budget=profile["budget_evals"])
    return {"run": r, "cases": size, "theta_final": _at(res["curve"], profile["budget_evals"]),
            "case_distance": res["case_distance"], "curve": res["curve"]}


def d03(spec, profile, jobs):
    runs = profile["reopt_runs"]
    sizes = _sizes(len(load_casebase()))
    rows = pmap(_d03_job, [(profile, r, s) for s in sizes for r in range(runs)], jobs)
    budget = profile["budget_evals"]
    target = median([r["theta_final"] for r in rows if r["cases"] == 0])
    for r in rows:
        r["evals_to_target"] = _evals_to(r["curve"], target)
    write_csv(results_dir(spec.id) / "data.csv", [{k: v for k, v in r.items() if k != "curve"} for r in rows])
    med = {s: median([r["theta_final"] for r in rows if r["cases"] == s]) for s in sizes}
    reach = {s: median([r["evals_to_target"] if r["evals_to_target"] is not None else budget + 1
                        for r in rows if r["cases"] == s]) for s in sizes}
    dist = {s: median([r["case_distance"] for r in rows if r["cases"] == s]) for s in sizes}
    return {"headline": f"θ final médian : 0 cas {med[0]:.4f} → {sizes[-1]} cas {med[sizes[-1]]:.4f} ; évaluations "
                        f"jusqu'à la cible {reach[0]:.0f} → {reach[sizes[-1]]:.0f}", "verdict": "OK",
            "markdown": f"Procédé k = 4 ; sous-bases tirées de A-03 (ordre aléatoire fixe) ; 0 cas = GP à froid. "
                        f"Cible = θ final médian à 0 cas ({target:.4f}).\n\n"
                        + md_table(["Cas dans la base", "Distance du plus proche", "θ final médian",
                                    "Évaluations jusqu'à la cible"],
                                   [[s, "—" if dist[s] is None else f"{dist[s]:.3f}", f"{med[s]:.4f}",
                                     "> budget" if reach[s] > budget else f"{reach[s]:.0f}"] for s in sizes]),
            "plot": {"kind": "lines", "panels": [
                {"title": "θ final médian selon la taille de la base", "xlabel": "cas dans la base",
                 "ylabel": "θ final", "marker": True, "series": {"GP-C": {"x": sizes, "y": [med[s] for s in sizes]}}},
                {"title": "Évaluations jusqu'à la cible", "xlabel": "cas dans la base", "ylabel": "évaluations",
                 "marker": True, "series": {"GP-C": {"x": sizes, "y": [reach[s] for s in sizes]}}}]}}


# ---------------------------------------------------------------------------- D-04 : cycle complet
PERIOD = 10.0          # la consigne alterne entre 1 et 0 toutes les 10 s (exploitation continue)
WINDOW = 200           # W : fenêtre glissante de l'éq. (window_cost), en pas de commande (10 s)
TAU = 0.2              # θ_th = (1 + τ) × coût fenêtré obtenu lors du déploiement de la loi


def _ref_steps(horizon):
    return [(t, 0.0 if i % 2 == 0 else 1.0) for i, t in enumerate(
        [PERIOD * (j + 1) for j in range(int(horizon / PERIOD))])]


def _operate(laws_times, params, horizon):
    """Exploitation : laws_times = [(t_début, loi)] ; retourne erreurs et coûts par pas."""
    d = dyn.build("mass_spring", dict(params))
    dt = PLANT["dt"]
    fns = [(int(round(t / dt)), law_from(l).compile()) for t, l in laws_times]
    k = {"n": 0}

    def law(env):
        n = k["n"]
        k["n"] += 1
        f = fns[0][1]
        for start, g in fns:
            if n >= start:
                f = g
        return f(env)
    out = d.run_scenario(law, int(round(horizon / dt)), dt, reference=PLANT["reference"], ref_steps=_ref_steps(horizon))
    eps = PLANT["epsilon"]
    costs = [e * e + eps * s * s for e, s in zip(out["error"], out["sigma"])]
    return out["error"], costs, out["diverged"]


def detection_time(old_law, horizon):
    """Premier instant où le coût fenêtré de la loi en place sur le nouveau procédé dépasse le seuil."""
    _, c_old, _ = _operate([(0.0, old_law)], PLANT["params"], horizon)
    _, c_new, div = _operate([(0.0, old_law)], NEW, horizon)
    th = (1 + TAU) * sum(c_old[:WINDOW]) / WINDOW
    for t in range(WINDOW, len(c_new) + 1):
        if sum(c_new[t - WINDOW:t]) / WINDOW > th:
            return t * PLANT["dt"], th
    return None, th


def cycle(profile, r, variant, old, cb, ck=None):
    """Déclenchement → ré-optimisation (durée = évaluations × 0,0125 s, ou exécuteur checkpointé) → remplacement."""
    from .variants import ck_params, run_checkpointed
    t_det, th = detection_time(old.best.to_dict(), 3 * PERIOD * 2)
    base = next(b for b in BASES if variant in (b, WITH_C[b]))
    init = "cas" if variant == WITH_C[base] else "population"
    v, label = config_for(base, init)
    extra = stored_population(old, profile) if init == "population" else []
    if ck is None:
        res = run(v, profile, REOPT_SEED0 + r, params=NEW, casebase=cb if init == "cas" else None, extra_seeds=extra)
        t_opt = res["evaluations"] * TIME_PER_EVAL
        stats = {}
    else:
        eng, cnt, info = build(v, profile, REOPT_SEED0 + r, params=NEW, casebase=cb if init == "cas" else None,
                               extra_seeds=extra)
        from app.modules.checkpoint.executor import CheckpointedExecutor
        from .common import GPUnitTask
        from .variants import finish
        st = CheckpointedExecutor(ck).run(GPUnitTask(eng, variable_time=True))
        res = finish(v, eng, cnt, info, 0.0, stats=st)
        t_opt, stats = st["sim_time"], st
    old_theta = plant_eval("mass_spring", NEW)[1](old.best)
    stable, _, _ = long_term_ok(res["law"], profile["long_horizon"], NEW)
    accepted = res["theta"] < old_theta and stable
    t_dep = (t_det or 0.0) + t_opt
    return {"run": r, "variant": v, "config": label, "detection_s": t_det, "threshold": th,
            "optimization_s": t_opt, "deploy_s": t_dep if accepted else None, "accepted": accepted,
            "rejected_reason": None if accepted else ("instable sur horizon long" if not stable else "pas meilleure"),
            "old_theta": old_theta, "new_theta": res["theta"], "evaluations": res["evaluations_total"],
            "new_law": res["law"], "failures": stats.get("failures"), "evaluations_recomputed":
                res["evaluations_recomputed"]}


def tracking(rows):
    """IAE total sur un horizon commun aux configurations d'un même run (loi en place puis nouvelle loi)."""
    by_run = {}
    for r in rows:
        by_run.setdefault(r["run"], []).append(r)
    for rs in by_run.values():
        t_end = max((r["deploy_s"] or r["detection_s"] or 0.0) for r in rs) + 2 * PERIOD
        horizon = PERIOD * 2 * (int(t_end / (2 * PERIOD)) + 1)
        for r in rs:
            laws = [(0.0, r["_old"])] + ([(r["deploy_s"], r["new_law"])] if r["accepted"] else [])
            err, _, div = _operate(laws, NEW, horizon)
            r["horizon_s"] = horizon
            r["iae_total"] = sum(abs(e) for e in err) * PLANT["dt"] if not div else None
    return rows


def _d04_job(args):
    profile, r = args
    old = old_run(profile, r)
    cb = history_base(old)
    rows = []
    for v in ORDER:
        x = cycle(profile, r, v, old, cb)
        x["_old"] = old.best.to_dict()
        rows.append(x)
    return tracking(rows)


def d04(spec, profile, jobs):
    runs = profile["reopt_runs"]
    rows = [x for xs in pmap(_d04_job, [(profile, r) for r in range(runs)], jobs) for x in xs]
    for r in rows:
        r.pop("_old")
        r["new_law"] = str(law_from(r["new_law"]))
    write_csv(results_dir(spec.id) / "data.csv", rows)
    ref = {r["run"]: r for r in rows if r["variant"] == "standard"}
    trows, summ = [], {}
    for v in ORDER:
        rs = sorted((r for r in rows if r["variant"] == v), key=lambda r: r["run"])
        iae = [r["iae_total"] for r in rs]
        p = wilcoxon(iae, [ref[r["run"]]["iae_total"] for r in rs])[1] if v != "standard" else None
        summ[v] = {"iae": median(iae), "deploy": median([r["deploy_s"] for r in rs if r["accepted"]]),
                   "opt": median([r["optimization_s"] for r in rs]), "accepted": sum(r["accepted"] for r in rs),
                   "p": p, "n": len(rs)}
        trows.append([rs[0]["config"], f"{median([r['detection_s'] for r in rs if r['detection_s']]) or 0:.1f}",
                      f"{summ[v]['opt']:.1f}", "—" if summ[v]["deploy"] is None else f"{summ[v]['deploy']:.1f}",
                      f"{summ[v]['accepted']}/{len(rs)}", f"{summ[v]['iae']:.2f}",
                      "—" if p is None else f"{p:.3g}"])
    best = min(ORDER, key=lambda v: summ[v]["iae"])
    return {"headline": f"erreur de suivi cumulée médiane : GP {summ['standard']['iae']:.2f}, meilleure "
                        f"{SHORT[best]} {summ[best]['iae']:.2f} ; nouvelle loi acceptée GP "
                        f"{summ['standard']['accepted']}/{runs}", "verdict": "OK", "summary": summ,
            "markdown": f"Exploitation continue (consigne alternant 1 / 0 toutes les {PERIOD:.0f} s). À t = 0, k : 2 → 4. "
                        f"Déclenchement (éq. trigger) : coût fenêtré sur W = {WINDOW} pas > (1 + {TAU}) × coût "
                        f"fenêtré au déploiement. Ré-optimisation : variantes sans C depuis la population stockée "
                        f"(article), variantes avec C depuis la base de cas (A-03 + historique du plant) ; durée = "
                        f"évaluations × {TIME_PER_EVAL} s. Remplacement si θ nouvelle < θ ancienne et loi stable sur "
                        f"{profile['long_horizon']:.0f} s. IAE total sur un horizon commun aux configurations d'un "
                        f"même run ; p = Wilcoxon apparié contre GP.\n\n"
                        + md_table(["Configuration", "Détection (s)", "Optimisation (s)", "Déploiement (s)",
                                    "Nouvelle loi acceptée", "IAE total médian", "p"], trows),
            "plot": {"kind": "boxes", "title": "Cycle complet en ligne par configuration",
                     "groups": [SHORT[v] for v in ORDER], "metrics": ["optimization_s", "iae_total"],
                     "labels": {"optimization_s": "Durée de ré-optimisation (s)", "iae_total": "IAE total"},
                     "data": {k: {SHORT[v]: [r[k] for r in rows if r["variant"] == v] for v in ORDER}
                              for k in ("optimization_s", "iae_total")}}}


# ---------------------------------------------------------------------------- D-05 : sensibilité du déclencheur
D05_WINDOWS = [100, 200, 400]     # W en pas de commande (5, 10, 20 s)
D05_TAUS = [0.1, 0.2, 0.5]        # θ_th = (1 + τ) × coût fenêtré au déploiement
D05_NOISE = 0.1                   # bruit de mesure pour les fausses alertes et la détection bruitée
D05_HORIZON_DET = 60.0            # horizon de détection sur le procédé modifié (s)
D05_HORIZON_FA = 120.0            # horizon d'exploitation sans changement pour compter les fausses alertes (s)


def _step_costs(law_dict, params, horizon, noise=0.0, seed=0):
    """Coûts par pas e² + ℧σ² de la loi en place, en exploitation continue (même consigne que D-04)."""
    d = dyn.build("mass_spring", dict(params))
    dt = PLANT["dt"]
    f = law_from(law_dict).compile()
    out = d.run_scenario(f, int(round(horizon / dt)), dt, reference=PLANT["reference"],
                         ref_steps=_ref_steps(horizon), noise=noise, rng=random.Random(seed))
    eps = PLANT["epsilon"]
    return [e * e + eps * s * s for e, s in zip(out["error"], out["sigma"])], out["diverged"]


def _first_alarm(costs, w, th, start):
    """Premier pas t ≥ start (fin de fenêtre) où la moyenne des w derniers coûts dépasse th ; None sinon."""
    if len(costs) < max(w, start):
        return None
    s = sum(costs[max(w, start) - w:max(w, start)])
    t = max(w, start)
    while True:
        if s / w > th:
            return t
        if t >= len(costs):
            return None
        s += costs[t] - costs[t - w]
        t += 1


def _d05_job(args):
    profile, r = args
    old = old_run(profile, r).best.to_dict()
    dt = PLANT["dt"]
    seed = 7 + r
    nom_clean, _ = _step_costs(old, PLANT["params"], D05_HORIZON_FA)
    nom_noisy, _ = _step_costs(old, PLANT["params"], D05_HORIZON_FA, D05_NOISE, seed)
    new_clean, div_c = _step_costs(old, NEW, D05_HORIZON_DET)
    new_noisy, div_n = _step_costs(old, NEW, D05_HORIZON_DET, D05_NOISE, seed)
    rows = []
    for w in D05_WINDOWS:
        for tau in D05_TAUS:
            th_c = (1 + tau) * sum(nom_clean[:w]) / w          # coût au déploiement mesuré sans bruit (D-04)
            th_n = (1 + tau) * sum(nom_noisy[:w]) / w          # coût au déploiement mesuré avec bruit
            det_c = _first_alarm(new_clean, w, th_c, w)
            det_n = _first_alarm(new_noisy, w, th_n, w)
            fa_c = _first_alarm(nom_clean, w, th_c, w + 1)      # alerte sans changement du procédé = fausse alerte
            fa_n = _first_alarm(nom_noisy, w, th_n, w + 1)
            rows.append({"run": r, "W_steps": w, "W_s": w * dt, "tau": tau, "threshold": th_c,
                         "detected": det_c is not None, "detection_s": None if det_c is None else det_c * dt,
                         "detected_noisy": det_n is not None,
                         "detection_noisy_s": None if det_n is None else det_n * dt,
                         "false_alarm": fa_c is not None, "false_alarm_s": None if fa_c is None else fa_c * dt,
                         "false_alarm_noisy": fa_n is not None,
                         "false_alarm_noisy_s": None if fa_n is None else fa_n * dt,
                         "diverged_new": bool(div_c or div_n)})
    return rows


def d05(spec, profile, jobs):
    runs = profile["reopt_runs"]
    rows = [x for xs in pmap(_d05_job, [(profile, r) for r in range(runs)], jobs) for x in xs]
    write_csv(results_dir(spec.id) / "data.csv", rows)
    trows, summ, groups, det_data, det_noisy_data = [], {}, [], {}, {}
    for w in D05_WINDOWS:
        for tau in D05_TAUS:
            rs = [x for x in rows if x["W_steps"] == w and x["tau"] == tau]
            key = f"W={w * PLANT['dt']:.0f} s, τ={tau}"
            groups.append(key)
            det = [x["detection_s"] for x in rs if x["detected"]]
            detn = [x["detection_noisy_s"] for x in rs if x["detected_noisy"]]
            det_data[key], det_noisy_data[key] = det, detn
            s = {"detected": len(det), "detected_noisy": len(detn), "n": len(rs),
                 "detection_median_s": median(det) if det else None,
                 "detection_noisy_median_s": median(detn) if detn else None,
                 "false_alarms": sum(x["false_alarm"] for x in rs),
                 "false_alarms_noisy": sum(x["false_alarm_noisy"] for x in rs)}
            summ[key] = s
            f = lambda v: "—" if v is None else f"{v:.1f}"
            trows.append([f"{w} ({w * PLANT['dt']:.0f} s)", f"{tau}", f"{s['detected']}/{s['n']}",
                          f(s["detection_median_s"]), f"{s['detected_noisy']}/{s['n']}",
                          f(s["detection_noisy_median_s"]), f"{s['false_alarms']}/{s['n']}",
                          f"{s['false_alarms_noisy']}/{s['n']}"])
    ref = summ[f"W={WINDOW * PLANT['dt']:.0f} s, τ={TAU}"]
    ok = ref["detected"] == ref["n"] and ref["false_alarms_noisy"] <= 0.05 * ref["n"]
    robust = [k for k, s in summ.items() if s["detected_noisy"] == s["n"] and s["false_alarms_noisy"] == 0]
    return {"headline": f"réglage de D-04 (W = {WINDOW} pas, τ = {TAU}) : détection {ref['detected']}/{ref['n']} "
                        f"en {ref['detection_median_s'] or 0:.1f} s (médiane), fausses alertes sous bruit "
                        f"{ref['false_alarms_noisy']}/{ref['n']} ; réglages sans fausse alerte et à détection "
                        f"complète sous bruit : {len(robust)}/{len(summ)}",
            "verdict": "OK" if ok else "À DISCUTER", "summary": summ,
            "markdown": f"Loi en place : GP standard appris sur le procédé nominal (graine 43 + r). Exploitation "
                        f"continue (consigne alternant 1 / 0 toutes les {PERIOD:.0f} s, comme D-04). Détection : "
                        f"procédé modifié (k : 2 → 4) sur {D05_HORIZON_DET:.0f} s ; fausses alertes : procédé "
                        f"nominal inchangé sur {D05_HORIZON_FA:.0f} s. Seuil θ_th = (1 + τ) × coût moyen des W "
                        f"premiers pas sur le procédé nominal, mesuré dans les mêmes conditions (sans ou avec bruit "
                        f"de mesure {D05_NOISE}). Une fausse alerte est un dépassement du seuil sans changement du "
                        f"procédé.\n\n"
                        + md_table(["W (pas)", "τ", "Détection", "Délai médian (s)", "Détection sous bruit",
                                    "Délai médian sous bruit (s)", "Fausses alertes", "Fausses alertes sous bruit"],
                                   trows)
                        + "\n\nRéglages sans fausse alerte et à détection complète sous bruit : "
                        + (", ".join(robust) if robust else "aucun") + ".",
            "plot": {"kind": "boxes", "title": "Délai de détection selon W et τ",
                     "groups": groups, "metrics": ["detection_s", "detection_noisy_s"],
                     "labels": {"detection_s": "Délai de détection (s)",
                                "detection_noisy_s": "Délai de détection sous bruit (s)"},
                     "data": {"detection_s": det_data, "detection_noisy_s": det_noisy_data}}}
