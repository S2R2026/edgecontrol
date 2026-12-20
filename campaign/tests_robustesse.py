"""Axe C — robustesse des lois produites par GP et ses variantes (lois de B-01) : bruit (C-01), perturbation
(C-02), retard réseau (C-03), variations du procédé (C-04), horizon long (C-05), autres procédés (C-06)."""
import random

from app.modules.plants import dynamics as dyn
from app.modules.scenarios import metrics as scenario_metrics

from .common import PLANT, md_table, pmap, read_json, results_dir, write_csv
from .variants import GP_SEED0, ORDER, SHORT, law_from, median, plant_eval, run

UNSTABLE_IAE = 50.0


def laws_b01():
    data = read_json(results_dir("B-01") / "laws.json")
    return [(v, x["seed"], x["law"]) for v in ORDER for x in data.get(v, [])]


def metrics(law, scenario, params=None, delay_ms=0, seed=0, kind="mass_spring"):
    """Indicateurs d'une loi dans un scénario, sur un procédé éventuellement modifié et retardé."""
    d = dyn.build(kind, dict(params) if params else (dict(PLANT["params"]) if kind == "mass_spring" else None))
    if delay_ms:
        d.delay_steps = int(round(delay_ms / 1000 / PLANT["dt"]))
    dt = PLANT["dt"]
    sc = {"duration": 10.0, "reference": PLANT["reference"], **scenario}
    try:
        out = d.run_scenario(law_from(law).compile(), int(round(sc["duration"] / dt)), dt,
                             reference=sc["reference"],
                             disturbances=[(x["t"], x["amplitude"]) for x in sc.get("disturbances", [])],
                             noise=sc.get("noise", 0.0), rng=random.Random(seed))
    except (OverflowError, ValueError, ZeroDivisionError):
        return {"diverged": True}
    m = scenario_metrics.compute(out, sc, dt)
    m["diverged"] = bool(out["diverged"]) or (m.get("iae") or 0) > UNSTABLE_IAE
    return m


def _med(rows, key, **flt):
    vals = [r[key] for r in rows if all(r[k] == v for k, v in flt.items()) and r.get(key) is not None
            and not r.get("diverged")]
    return median(vals)


def _by_level(rows, levels, level_key, metric_list):
    return {m: {SHORT[v]: {"x": levels, "y": [_med(rows, m, variant=v, **{level_key: lv}) for lv in levels]}
                for v in ORDER} for m in metric_list}


def _ratio_vs_gp(value, ref):
    return None if value is None or not ref else value / ref


# ---------------------------------------------------------------------------- C-01 bruit
NOISE = [0.0, 0.02, 0.05, 0.1]


def _c01_job(args):
    variant, seed, law, noise, draws = args
    ms = [metrics(law, {"noise": noise}, seed=k) for k in range(draws if noise else 1)]
    ok = [m for m in ms if not m["diverged"]]
    avg = lambda k: (sum(m[k] for m in ok) / len(ok)) if ok else None
    return {"variant": variant, "seed": seed, "noise": noise, "iae": avg("iae"), "energy": avg("energy"),
            "chatter": avg("chatter"), "steady_error": avg("steady_error"), "diverged": not ok}


def c01(spec, profile, jobs):
    rows = pmap(_c01_job, [(v, s, law, n, profile["robust_seeds"]) for v, s, law in laws_b01() for n in NOISE], jobs)
    write_csv(results_dir(spec.id) / "data.csv", rows)
    hi = NOISE[-1]
    trows, ratio = [], {}
    for v in ORDER:
        i0, i1 = _med(rows, "iae", variant=v, noise=0.0), _med(rows, "iae", variant=v, noise=hi)
        ch = _med(rows, "chatter", variant=v, noise=hi)
        ratio[v] = _ratio_vs_gp(i1, i0)
        trows.append([SHORT[v], f"{i0:.3f}", f"{i1:.3f}", f"{ratio[v]:.2f}", f"{ch:.2f}",
                      f"{_med(rows, 'energy', variant=v, noise=hi):.2f}"])
    worse = [SHORT[v] for v in ORDER[1:] if ratio[v] > ratio["standard"] * 1.1]
    return {"headline": f"IAE sous bruit 0,1 / IAE sans bruit : GP {ratio['standard']:.2f} ; dégradation > GP "
                        f"+10 % : {', '.join(worse) or 'aucune variante'}",
            "verdict": "OK" if not worse else "À DISCUTER", "ratio": ratio,
            "iae_noise": {v: _med(rows, "iae", variant=v, noise=hi) for v in ORDER},
            "markdown": f"Lois de B-01 ; bruit de mesure gaussien d'écart-type 0 à {hi} ; "
                        f"{profile['robust_seeds']} tirages par loi et niveau ; médianes par configuration.\n\n"
                        + md_table(["Configuration", "IAE sans bruit", f"IAE bruit {hi}", "Rapport",
                                    f"Chatter bruit {hi}", f"Énergie bruit {hi}"], trows),
            "plot": {"kind": "lines", "panels": [
                {"title": t, "xlabel": "écart-type du bruit", "ylabel": t, "marker": True, "series": s}
                for t, s in zip(["IAE", "Chatter", "Énergie ∫σ²"],
                                _by_level(rows, NOISE, "noise", ["iae", "chatter", "energy"]).values())]}}


# ---------------------------------------------------------------------------- C-02 perturbation
SHOCKS = [0.2, 0.5, 1.0]


def _c02_job(args):
    variant, seed, law, a = args
    m = metrics(law, {"duration": 25.0, "disturbances": [{"t": 10.0, "amplitude": -a}]})
    return {"variant": variant, "seed": seed, "shock": a, "recovery_time": m.get("recovery_time"),
            "peak_deviation": m.get("peak_deviation"), "iae_after": m.get("iae_after"), "diverged": m["diverged"]}


def c02(spec, profile, jobs):
    rows = pmap(_c02_job, [(v, s, law, a) for v, s, law in laws_b01() for a in SHOCKS], jobs)
    write_csv(results_dir(spec.id) / "data.csv", rows)
    trows = [[SHORT[v], a, f"{_med(rows, 'recovery_time', variant=v, shock=a):.2f}",
              f"{_med(rows, 'peak_deviation', variant=v, shock=a):.3f}",
              f"{_med(rows, 'iae_after', variant=v, shock=a):.3f}"] for v in ORDER for a in SHOCKS]
    rec = {v: _med(rows, "recovery_time", variant=v, shock=0.5) for v in ORDER}
    worse = [SHORT[v] for v in ORDER[1:] if rec[v] > rec["standard"] * 1.1]
    return {"headline": f"choc 0,5 : temps de retour médian GP {rec['standard']:.2f} s ; plus lent que GP : "
                        f"{', '.join(worse) or 'aucune variante'}", "verdict": "OK" if not worse else "À DISCUTER",
            "markdown": "Choc sur la position à t = 10 s, simulation de 25 s, lois de B-01 (médianes).\n\n" +
                        md_table(["Configuration", "Choc", "Temps de retour (s)", "Écart maximal", "IAE après"],
                                 trows),
            "plot": {"kind": "lines", "panels": [
                {"title": t, "xlabel": "amplitude du choc", "ylabel": t, "marker": True, "series": s}
                for t, s in zip(["Temps de retour (s)", "IAE après le choc"],
                                _by_level(rows, SHOCKS, "shock", ["recovery_time", "iae_after"]).values())]}}


# ---------------------------------------------------------------------------- C-03 retard
DELAYS = [0, 50, 100, 200, 400]


def _c03_job(args):
    variant, seed, law, ms = args
    m = metrics(law, {"duration": 15.0}, delay_ms=ms)
    return {"variant": variant, "seed": seed, "delay_ms": ms, "iae": m.get("iae"), "overshoot": m.get("overshoot"),
            "diverged": m["diverged"]}


def c03(spec, profile, jobs):
    rows = pmap(_c03_job, [(v, s, law, ms) for v, s, law in laws_b01() for ms in DELAYS], jobs)
    write_csv(results_dir(spec.id) / "data.csv", rows)
    unstable = {(v, ms): sum(r["diverged"] for r in rows if r["variant"] == v and r["delay_ms"] == ms) /
                max(1, sum(1 for r in rows if r["variant"] == v and r["delay_ms"] == ms)) for v in ORDER for ms in DELAYS}
    trows = [[SHORT[v]] + [f"{100 * unstable[(v, ms)]:.0f} %" for ms in DELAYS] +
             [f"{_med(rows, 'iae', variant=v, delay_ms=200) or float('nan'):.3f}"] for v in ORDER]
    worse = [SHORT[v] for v in ORDER[1:] if unstable[(v, 200)] > unstable[("standard", 200)]]
    return {"headline": f"lois instables à 200 ms : GP {100 * unstable[('standard', 200)]:.0f} % ; plus que GP : "
                        f"{', '.join(worse) or 'aucune variante'}", "verdict": "OK" if not worse else "À DISCUTER",
            "unstable_200": {v: unstable[(v, 200)] for v in ORDER},
            "markdown": f"Retard aller-retour plant–CVM, simulation de 15 s ; instable = divergence ou IAE > "
                        f"{UNSTABLE_IAE:.0f}.\n\n" + md_table(["Configuration"] + [f"Instables {ms} ms" for ms in DELAYS]
                                                             + ["IAE médian 200 ms"], trows),
            "plot": {"kind": "lines", "panels": [{"title": "Part de lois instables selon le retard",
                                                  "xlabel": "retard aller-retour (ms)", "ylabel": "part instable",
                                                  "marker": True,
                                                  "series": {SHORT[v]: {"x": DELAYS,
                                                                        "y": [unstable[(v, ms)] for ms in DELAYS]}
                                                             for v in ORDER}}]}}


# ---------------------------------------------------------------------------- C-04 variations du procédé
FACTORS = [0.5, 0.75, 1.0, 1.5, 2.0]


def _c04_job(args):
    variant, seed, law, param, f = args
    params = {**PLANT["params"], param: PLANT["params"][param] * f}
    th = plant_eval("mass_spring", params)[1](law_from(law))
    return {"variant": variant, "seed": seed, "param": param, "factor": f, "theta": th if th < 1e5 else None,
            "diverged": th >= 1e5}


def c04(spec, profile, jobs):
    rows = pmap(_c04_job, [(v, s, law, p, f) for v, s, law in laws_b01() for p in ("m", "k", "c") for f in FACTORS],
                jobs)
    write_csv(results_dir(spec.id) / "data.csv", rows)
    rel = {}
    for v in ORDER:
        base = {r["seed"]: r["theta"] for r in rows if r["variant"] == v and r["factor"] == 1.0 and r["param"] == "m"}
        rs = [r["theta"] / base[r["seed"]] for r in rows if r["variant"] == v and r["factor"] != 1.0
              and r["theta"] is not None and base.get(r["seed"])]
        div = sum(r["diverged"] for r in rows if r["variant"] == v) / max(1, sum(1 for r in rows if r["variant"] == v))
        rel[v] = (median(rs), div)
    panels = [{"title": f"θ médian selon {p} / {p}₀", "xlabel": f"{p} / {p}₀", "ylabel": "θ médian", "marker": True,
               "series": {SHORT[v]: {"x": FACTORS, "y": [_med(rows, "theta", variant=v, param=p, factor=f)
                                                          for f in FACTORS]} for v in ORDER}} for p in ("m", "k", "c")]
    worse = [SHORT[v] for v in ORDER[1:] if rel[v][0] > rel["standard"][0] * 1.1]
    return {"headline": f"θ relatif médian hors nominal : GP ×{rel['standard'][0]:.2f} ; plus sensibles que GP : "
                        f"{', '.join(worse) or 'aucune variante'}", "verdict": "OK" if not worse else "À DISCUTER",
            "markdown": "Lois de B-01 appliquées au procédé modifié (un paramètre à la fois). θ relatif = θ sur le "
                        "procédé modifié / θ sur le procédé nominal, pour la même loi.\n\n" +
                        md_table(["Configuration", "θ relatif médian", "Part de divergences"],
                                 [[SHORT[v], f"×{rel[v][0]:.2f}", f"{100 * rel[v][1]:.1f} %"] for v in ORDER]),
            "plot": {"kind": "lines", "panels": panels}}


# ---------------------------------------------------------------------------- C-05 horizon long
def tail_error(law, horizon, params=None):
    d = dyn.build("mass_spring", dict(params or PLANT["params"]))
    dt = PLANT["dt"]
    n = int(round(horizon / dt))
    try:
        out = d.run_scenario(law_from(law).compile(), n, dt, reference=PLANT["reference"])
    except (OverflowError, ValueError, ZeroDivisionError):
        return float("inf")
    if len(out["alpha"]) < n or out["diverged"]:
        return float("inf")
    last = out["alpha"][-int(round(10.0 / dt)):]
    a0 = lambda a: a[0] if isinstance(a, (list, tuple)) else a
    return sum(abs(PLANT["reference"] - a0(a)) for a in last) / len(last)


def long_term_ok(law, horizon, params=None):
    e10, e_long = tail_error(law, 10.0, params), tail_error(law, horizon, params)
    return e_long <= max(0.2, 3 * e10), e10, e_long


def _c05_job(args):
    variant, seed, law, horizon = args
    ok, e10, el = long_term_ok(law, horizon)
    return {"variant": variant, "seed": seed, "error_10s": e10, "error_long": el, "stable": ok}


def c05(spec, profile, jobs):
    h = profile["long_horizon"]
    rows = pmap(_c05_job, [(v, s, law, h) for v, s, law in laws_b01()], jobs)
    write_csv(results_dir(spec.id) / "data.csv", rows)
    share = {v: sum(r["stable"] for r in rows if r["variant"] == v) / max(1, sum(1 for r in rows if r["variant"] == v))
             for v in ORDER}
    worse = [SHORT[v] for v in ORDER[1:] if share[v] < share["standard"]]
    return {"headline": f"lois stables sur {h:.0f} s : GP {100 * share['standard']:.0f} % ; moins que GP : "
                        f"{', '.join(worse) or 'aucune variante'}", "verdict": "OK" if not worse else "À DISCUTER",
            "stable_share": share,
            "markdown": f"Erreur moyenne des 10 dernières secondes sur 10 s et sur {h:.0f} s ; stable si l'erreur à "
                        f"{h:.0f} s ≤ max(0,2 ; 3 × erreur à 10 s). Une loi instable ne doit pas être déployée "
                        f"(règle de remplacement de D-04).\n\n" +
                        md_table(["Configuration", "Lois stables", "Erreur médiane 10 s", f"Erreur médiane {h:.0f} s"],
                                 [[SHORT[v], f"{100 * share[v]:.0f} %",
                                   f"{median([r['error_10s'] for r in rows if r['variant'] == v]):.4f}",
                                   f"{median([r['error_long'] for r in rows if r['variant'] == v]):.4f}"]
                                  for v in ORDER]),
            "plot": {"kind": "bars", "title": f"Part de lois stables sur {h:.0f} s",
                     "panels": [{"title": "", "categories": [SHORT[v] for v in ORDER], "ylabel": "part stable",
                                 "series": {"lois stables": {"values": [share[v] for v in ORDER]}}}]}}


# ---------------------------------------------------------------------------- C-06 autres procédés
OTHER = {"Moteur à courant continu": "dc_motor", "Procédé instable": "unstable", "Réservoir non linéaire": "tank"}
C06_VARIANTS = ["standard", "memetic", "rl", "memetic_rl"]


def _c06_job(args):
    profile, label, variant, seed = args
    kind = OTHER[label]
    r = run(variant, profile, seed, kind=kind, params={})
    m = metrics(r["law"], {}, kind=kind)
    return {"plant": label, "variant": variant, "seed": seed, "theta": r["theta"], "iae": m.get("iae"),
            "overshoot": m.get("overshoot"), "energy": m.get("energy"), "evaluations": r["evaluations"],
            "diverged": m["diverged"]}


def c06(spec, profile, jobs):
    seeds = [GP_SEED0 + i for i in range(profile["other_seeds"])]
    rows = pmap(_c06_job, [(profile, p, v, s) for p in OTHER for v in C06_VARIANTS for s in seeds], jobs)
    write_csv(results_dir(spec.id) / "data.csv", rows)
    med = {(p, v): median([r["theta"] for r in rows if r["plant"] == p and r["variant"] == v])
           for p in OTHER for v in C06_VARIANTS}
    ranking = {p: [SHORT[v] for v in sorted(C06_VARIANTS, key=lambda v: med[(p, v)])] for p in OTHER}
    best = {p: ranking[p][0] for p in OTHER}
    consistent = max(list(best.values()).count(b) for b in best.values())
    return {"headline": "meilleure configuration par procédé : " + ", ".join(f"{p} {b}" for p, b in best.items()),
            "verdict": "OK" if consistent >= 2 else "À DISCUTER", "ranking": ranking,
            "markdown": f"GP et variantes M, R, MR sur trois autres procédés ({len(seeds)} graines ; la base de cas "
                        f"ne contient que des masse-ressort, C n'est donc pas évalué ici).\n\n" +
                        md_table(["Procédé"] + [SHORT[v] for v in C06_VARIANTS] + ["Classement"],
                                 [[p] + [f"{med[(p, v)]:.4f}" for v in C06_VARIANTS] + [" < ".join(ranking[p])]
                                  for p in OTHER]),
            "plot": {"kind": "bars", "title": "θ médian par procédé et configuration",
                     "panels": [{"title": p, "categories": [SHORT[v] for v in C06_VARIANTS], "ylabel": "θ médian",
                                 "series": {"θ": {"values": [med[(p, v)] for v in C06_VARIANTS]}}} for p in OTHER]}}
