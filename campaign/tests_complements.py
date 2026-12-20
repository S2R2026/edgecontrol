"""Tests complémentaires du plan.

GP-07 : sensibilité d'une loi apprise aux variations du procédé (m, k, c), sans ré-optimisation.
GP-08 : effet du retard réseau aller-retour de l'edge (0 à 400 ms) sur chaque loi.
GC-11 : scénario complet : changement du procédé, ré-optimisation par GP sur une CVM en panne,
        avec et sans checkpoint ; temps jusqu'au déploiement et erreur de suivi cumulée.
GP-09 : généralité de GP sur d'autres procédés (moteur à courant continu, procédé instable, réservoir).
GC-10 : effet du checkpoint sur la commande en boucle fermée. Tant que la nouvelle loi n'est pas
        prête (temps CVM mesuré par GC-05, avec ou sans checkpoint, sous pannes), le plant reste sous
        une loi de repli ; la loi GP est ensuite déployée. On mesure l'erreur de suivi supplémentaire
        due au délai de déploiement : c'est l'effet combiné de GP et du checkpoint sur le plant,
        que l'article (section 5.5) laisse ouvert.
"""
import csv
import random

from app.modules.algorithms.catalog import PIDDifferentialEvolution
from app.modules.control_law import parse, terminals_for
from app.modules.cost import evaluate_cost
from app.modules.gp import GPEngine
from app.modules.plants import dynamics as dyn
from app.modules.scenarios import metrics as scenario_metrics

from .common import (PLANT, fmt_ci, gp_config, md_table, mean_ci, paired_gain, pmap, plant_dynamics,
                     results_dir, write_csv)

GP_SEED0 = 43

# ---------------------------------------------------------------------------- GP-09
OTHER_PLANTS = {
    "Moteur à courant continu": {"kind": "dc_motor", "params": None},
    "Procédé instable (a = 0,8)": {"kind": "unstable", "params": None},
    "Réservoir (non linéaire)": {"kind": "tank", "params": None},
}
N7_KEYS = ["theta", "iae", "overshoot", "steady_error", "energy", "chatter_noise"]
N7_NOISE = 0.05


def _plant_eval(kind):
    d = dyn.build(kind, None)

    def ev(tree, seed):
        a, s = d.simulate(tree.compile(), PLANT["reference"], PLANT["steps"], PLANT["dt"], 0.0, random.Random(seed))
        if len(a) < PLANT["steps"]:
            return 1e6
        return evaluate_cost(PLANT["cost_fn"], a, s, PLANT["reference"], PLANT["epsilon"], PLANT["dt"])[0]
    return d, ev


def _metrics(d, tree, noise=0.0, seed=0):
    dt = PLANT["dt"]
    sc = {"duration": 10.0, "reference": PLANT["reference"], "noise": noise}
    out = d.run_scenario(tree.compile(), PLANT["steps"], dt, reference=PLANT["reference"], noise=noise,
                         rng=random.Random(seed))
    m = scenario_metrics.compute(out, sc, dt)
    m["diverged"] = bool(out["diverged"])
    return m


def _n7_job(args):
    profile, plant_label, method, seed = args
    spec = OTHER_PLANTS[plant_label]
    d, ev = _plant_eval(spec["kind"])
    terms = terminals_for(d.state_dim)
    if method == "GP":
        eng = GPEngine(gp_config(profile, seed), ev, terms)
        eng.initialize()
        while not eng.done:
            eng.step()
        tree, th, txt = eng.best, eng.best_cost, str(eng.best)
    else:
        algo = PIDDifferentialEvolution({"pop_size": profile["de_pop"], "iterations": profile["de_iterations"],
                                         "seed": seed}, ev, terms)
        algo.run()
        tree, th, txt = algo.best, algo.best_cost, str(algo.best)
    m = _metrics(d, tree)
    noisy = [_metrics(d, tree, N7_NOISE, s)["chatter"] for s in range(5)]
    return {"plant": plant_label, "method": method, "seed": seed, "theta": th, "iae": m.get("iae"),
            "overshoot": m.get("overshoot"), "steady_error": m.get("steady_error"), "energy": m.get("energy"),
            "chatter_noise": sum(noisy) / len(noisy), "diverged": m["diverged"], "expression": txt}


def gp_n7(spec, profile, jobs):
    seeds = [GP_SEED0 + i for i in range(profile["gp_seeds"])]
    items = [(profile, p, m, s) for p in OTHER_PLANTS for m in ("GP", "PID-DE") for s in seeds]
    rows = pmap(_n7_job, items, jobs)
    write_csv(results_dir(spec.id) / "data.csv", rows)
    stats = {}
    for p in OTHER_PLANTS:
        for m in ("GP", "PID-DE"):
            rs = [r for r in rows if r["plant"] == p and r["method"] == m and not r["diverged"]]
            stats[f"{p} | {m}"] = {k: mean_ci([r[k] for r in rs]) for k in N7_KEYS}
            stats[f"{p} | {m}"]["diverged"] = sum(r["diverged"] for r in rows if r["plant"] == p and r["method"] == m)
    labels = {"theta": "θ", "iae": "IAE", "overshoot": "Dépassement (%)", "steady_error": "Erreur finale",
              "energy": "Énergie", "chatter_noise": f"Chatter (bruit {N7_NOISE})"}
    table = md_table(["Procédé", "Méthode"] + list(labels.values()) + ["Divergences"],
                     [[p, m] + [fmt_ci(stats[f"{p} | {m}"][k], 4 if k in ("theta", "steady_error") else 2)
                                for k in labels] + [stats[f"{p} | {m}"]["diverged"]]
                      for p in OTHER_PLANTS for m in ("GP", "PID-DE")])
    wins = {p: f"θ GP {fmt_ci(stats[f'{p} | GP']['theta'], 3)} / PID-DE {fmt_ci(stats[f'{p} | PID-DE']['theta'], 3)}"
            for p in OTHER_PLANTS}
    return {"headline": " ; ".join(f"{p} : {v}" for p, v in wins.items()), "verdict": "OK", "stats": stats,
            "markdown": f"Moyenne ± IC95 sur {len(seeds)} graines par méthode et par procédé "
                        f"(référence 1, 10 s, pas 0,05 s, coût quadratique ℧ = 0,01).\n\n{table}",
            "plot": {"kind": "gp_n7", "stats": stats, "plants": list(OTHER_PLANTS), "keys": ["theta", "energy",
                                                                                           "chatter_noise"],
                     "labels": labels}}


# ---------------------------------------------------------------------------- GC-10
FALLBACK = "2*e"          # loi de repli tant que la nouvelle loi n'est pas déployée (P prudent)
SETTLE = 20.0             # durée de simulation après le déploiement


class _SwitchLaw:
    """Loi de repli jusqu'à l'instant de déploiement, puis loi GP (un appel par pas de temps)."""

    def __init__(self, fallback, law, switch_step):
        self.f, self.g, self.k, self.switch = fallback, law, 0, switch_step

    def __call__(self, env):
        out = self.f(env) if self.k < self.switch else self.g(env)
        self.k += 1
        return out


def _alpha0(a):
    return a[0] if isinstance(a, (list, tuple)) else a


def _iae_switch(d, before_text, after_text, switch_time, horizon):
    """IAE sur [0, horizon] : loi « before » jusqu'à switch_time, puis loi « after »."""
    dt = PLANT["dt"]
    law = _SwitchLaw(parse(before_text).compile(), parse(after_text).compile(), int(round(switch_time / dt)))
    out = d.run_scenario(law, int(round(horizon / dt)), dt, reference=PLANT["reference"])
    n = len(out["alpha"])
    iae = sum(abs(PLANT["reference"] - _alpha0(a)) for a in out["alpha"]) * dt
    if n < int(round(horizon / dt)):          # divergence : erreur de la dernière valeur sur le reste
        iae += abs(PLANT["reference"] - _alpha0(out["alpha"][-1])) * (horizon - n * dt) if n else 0.0
    return iae


def _paired_excess(args):
    """Erreur de suivi supplémentaire due au délai, pour une paire de runs (sans / avec checkpoint).

    Même horizon H = max(T_sans, T_avec) + 20 s pour les trois simulations ; erreur supplémentaire
    = IAE(déploiement à T) − IAE(déploiement immédiat). Aucune approximation de régime permanent.
    """
    before, after, plant_params, t_none, t_ckpt = args
    d = dyn.build(PLANT["kind"], plant_params)
    h = max(t_none, t_ckpt) + SETTLE
    ref = _iae_switch(d, before, after, 0.0, h)
    return {"excess_none": _iae_switch(d, before, after, t_none, h) - ref,
            "excess_ckpt": _iae_switch(d, before, after, t_ckpt, h) - ref, "horizon": h}


def _to_parser(expr):
    """Expression affichée (×, α0) → syntaxe du parseur (*, a0)."""
    return (expr.replace("×", "*").replace("α", "a").replace("∫e", "ie").replace("ė", "de"))


def _p99(xs):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(0.99 * len(xs)))]


def _gain_txt(g):
    return f"{g['gain_pct']:.1f} ± {g['ci95_pct']:.1f} %" if g["gain_pct"] is not None else "—"


def gc_b1(spec, profile, jobs):
    src = results_dir("GC-05") / "data.csv"
    with open(src, encoding="utf-8") as f:
        rows_in = [r for r in csv.DictReader(f) if r["strategy"] in ("aucun", "young")]
    pairs = {}
    for r in rows_in:
        pairs.setdefault((float(r["eta"]), int(r["run"])), {})[r["strategy"]] = r
    keys = sorted(k for k, v in pairs.items() if len(v) == 2)
    res = pmap(_paired_excess, [(FALLBACK, _to_parser(pairs[k]["aucun"]["law"]), PLANT["params"],
                                 float(pairs[k]["aucun"]["sim_time"]), float(pairs[k]["young"]["sim_time"]))
                                for k in keys], jobs)
    rows = []
    for k, e in zip(keys, res):
        for s, ex in (("aucun", e["excess_none"]), ("young", e["excess_ckpt"])):
            rows.append({"eta": k[0], "run": k[1], "strategy": s, "deploy_time": float(pairs[k][s]["sim_time"]),
                         "horizon": e["horizon"], "excess_iae": ex})
    write_csv(results_dir(spec.id) / "data.csv", rows)
    etas = sorted({r["eta"] for r in rows})
    out_rows, plot = [], {"etas": etas, "series": {}}
    for eta in etas:
        ex = {s: [r["excess_iae"] for r in sorted((r for r in rows if r["eta"] == eta and r["strategy"] == s),
                                                    key=lambda r: r["run"])] for s in ("aucun", "young")}
        g = paired_gain(ex["aucun"], ex["young"])
        out_rows.append([eta, fmt_ci(mean_ci(ex["aucun"])), fmt_ci(mean_ci(ex["young"])), _gain_txt(g),
                         f"{_p99(ex['aucun']):.1f}", f"{_p99(ex['young']):.1f}"])
        for s in ("aucun", "young"):
            plot["series"].setdefault(s, []).append({"mean": mean_ci(ex[s])["mean"], "ci": mean_ci(ex[s])["ci95"],
                                                     "p99": _p99(ex[s])})
    ref = next((r for r in out_rows if abs(r[0] - 0.05) < 1e-9), out_rows[0])
    return {"headline": f"η = {ref[0]} : erreur de suivi supplémentaire due au délai de déploiement "
                        f"{ref[1]} sans checkpoint, {ref[2]} avec (gain {ref[3]})",
            "verdict": "OK",
            "markdown": f"Loi de repli `σ = {FALLBACK}` jusqu'au déploiement de la loi GP, puis loi GP. Pour chaque "
                        f"paire de runs, les trois simulations (déploiement immédiat, sans checkpoint, avec checkpoint) "
                        f"couvrent le même horizon max(T) + {SETTLE:.0f} s ; erreur supplémentaire = IAE avec délai − "
                        f"IAE avec déploiement immédiat. Temps de déploiement = temps CVM mesuré par GC-05 (mêmes runs "
                        f"appariés).\n\n"
                        + md_table(["η (s⁻¹)", "Erreur supplémentaire sans checkpoint", "Avec checkpoint (Young)",
                                    "Gain apparié", "99ᵉ centile sans", "99ᵉ centile avec"], out_rows),
            "plot": {"kind": "gc_b1", **plot}}


# ---------------------------------------------------------------------------- utilitaires communs
def _laws_gp01():
    from .tests_gp import _laws
    return _laws()


def _groups():
    from .tests_gp import _groups as g
    return g()


def _summarize(rows, keys, by):
    from .tests_gp import _summarize as s
    return s(rows, keys, by)


def _run_on(d, law_tree, duration=10.0, noise=0.0, seed=0):
    """Boucle fermée sur un procédé quelconque : indicateurs + θ (même coût que l'article)."""
    dt = PLANT["dt"]
    steps = int(round(duration / dt))
    sc = {"duration": duration, "reference": PLANT["reference"], "noise": noise}
    out = d.run_scenario(law_tree.compile(), steps, dt, reference=PLANT["reference"], noise=noise,
                         rng=random.Random(seed))
    m = scenario_metrics.compute(out, sc, dt)
    diverged = bool(out["diverged"]) or len(out["alpha"]) < steps
    th = 1e6 if diverged else evaluate_cost(PLANT["cost_fn"], out["alpha"], out["sigma"], PLANT["reference"],
                                            PLANT["epsilon"], dt)[0]
    m.update(theta=th, diverged=diverged)
    return m


# ---------------------------------------------------------------------------- GP-07 : variations du procédé
VARIATIONS = [("nominal", {}), ("m × 0,5", {"m": 0.5}), ("m × 2", {"m": 2.0}), ("k × 0,5", {"k": 1.0}),
              ("k × 2", {"k": 4.0}), ("c × 0,33", {"c": 0.1}), ("c × 2", {"c": 0.6})]
V_KEYS = ["theta", "iae", "steady_error", "degradation_pct"]


def _variation_job(args):
    group, label, law, vname, over = args
    from .common import law_from
    d = dyn.build(PLANT["kind"], {**PLANT["params"], **over})
    tree = law_from(law)
    m = _run_on(d, tree)
    nominal = _run_on(plant_dynamics(), tree)["theta"]
    return {"group": group, "law": label, "variation": vname, "theta": None if m["diverged"] else m["theta"],
            "iae": None if m["diverged"] else m.get("iae"), "steady_error": None if m["diverged"] else m.get("steady_error"),
            "degradation_pct": None if m["diverged"] else 100 * (m["theta"] - nominal) / nominal,
            "diverged": m["diverged"]}


def gp_variations(spec, profile, jobs):
    items = [(g, lab, law, vn, ov) for g, lab, law in _laws_gp01() for vn, ov in VARIATIONS]
    rows = pmap(_variation_job, items, jobs)
    write_csv(results_dir(spec.id) / "data.csv", rows)
    stats = _summarize(rows, V_KEYS, ("group", "variation"))
    div = {}
    for r in rows:
        div[(r["group"], r["variation"])] = div.get((r["group"], r["variation"]), 0) + int(r["diverged"])
    levels = [v for v, _ in VARIATIONS]
    table = md_table(["Loi", "Procédé", "θ", "Dégradation de θ (%)", "IAE", "Erreur finale", "Divergences"],
                     [[g, v, fmt_ci(stats[f"{g} | {v}"]["theta"], 4), fmt_ci(stats[f"{g} | {v}"]["degradation_pct"], 1),
                       fmt_ci(stats[f"{g} | {v}"]["iae"], 2), fmt_ci(stats[f"{g} | {v}"]["steady_error"], 4),
                       div[(g, v)]] for g in _groups() for v in levels])
    gk, dk = stats["GP | k × 2"]["degradation_pct"], stats["PID-DE | k × 2"]["degradation_pct"]
    return {"headline": f"raideur doublée (k × 2) : θ dégradé de {fmt_ci(gk, 1)} % pour GP, "
                        f"{fmt_ci(dk, 1)} % pour PID-DE",
            "verdict": "OK", "stats": stats,
            "markdown": "Lois de GP-01 (30 GP, 30 PID-DE) et lois de l'article, apprises sur le procédé nominal "
                        "(m = 1, k = 2, c = 0,3) et appliquées sans ré-optimisation au procédé modifié. "
                        "Dégradation = (θ modifié − θ nominal) / θ nominal.\n\n" + table,
            "plot": {"kind": "by_level", "stats": stats, "levels": levels, "groups": _groups(),
                     "metrics": ["theta", "degradation_pct", "iae"], "xlabel": "Procédé"}}


# ---------------------------------------------------------------------------- GP-08 : retard réseau
DELAYS_MS = [0, 50, 100, 200, 400]
D_KEYS = ["theta", "iae", "overshoot", "chatter"]


def _delay_job(args):
    group, label, law, ms = args
    from .common import law_from
    d = plant_dynamics()
    d.delay_steps = int(round(ms / 1000 / PLANT["dt"]))
    m = _run_on(d, law_from(law), duration=15.0)
    ok = not m["diverged"] and m.get("iae") is not None and m["iae"] < 50
    return {"group": group, "law": label, "delay_ms": ms, "theta": m["theta"] if ok else None,
            "iae": m.get("iae") if ok else None, "overshoot": m.get("overshoot") if ok else None,
            "chatter": m.get("chatter") if ok else None, "diverged": not ok}


def gp_delay(spec, profile, jobs):
    rows = pmap(_delay_job, [(g, lab, law, ms) for g, lab, law in _laws_gp01() for ms in DELAYS_MS], jobs)
    write_csv(results_dir(spec.id) / "data.csv", rows)
    stats = _summarize(rows, D_KEYS, ("group", "delay_ms"))
    div = {}
    for r in rows:
        div[(r["group"], r["delay_ms"])] = div.get((r["group"], r["delay_ms"]), 0) + int(r["diverged"])
    table = md_table(["Loi", "Retard (ms)", "θ", "IAE", "Dépassement (%)", "Chatter", "Instables"],
                     [[g, ms] + [fmt_ci(stats[f"{g} | {ms}"][k], 4 if k == "theta" else 2) for k in D_KEYS]
                      + [div[(g, ms)]] for g in _groups() for ms in DELAYS_MS])
    n_gp = sum(1 for r in rows if r["group"] == "GP" and r["delay_ms"] == 0)
    return {"headline": f"retard 200 ms : IAE GP {fmt_ci(stats['GP | 200']['iae'])}, PID-DE "
                        f"{fmt_ci(stats['PID-DE | 200']['iae'])} ; instables à 400 ms : GP {div[('GP', 400)]}/{n_gp}, "
                        f"PID-DE {div[('PID-DE', 400)]}/{n_gp}",
            "verdict": "OK", "stats": stats,
            "markdown": "Retard aller-retour entre le plant et la CVM (pas de 0,05 s), simulation de 15 s. "
                        "Une loi est comptée instable si la simulation diverge ou si l'IAE dépasse 50.\n\n" + table,
            "plot": {"kind": "by_level", "stats": stats, "levels": DELAYS_MS, "groups": _groups(),
                     "metrics": ["iae", "overshoot", "chatter"], "xlabel": "Retard aller-retour (ms)"}}


# ---------------------------------------------------------------------------- GC-11 : ré-optimisation
NEW_PLANT = {"m": 1.0, "k": 4.0, "c": 0.3}   # changement du procédé : raideur doublée
REOPT_STRATS = ("aucun", "young")


class _Counter:
    def __init__(self, ev):
        self.ev, self.total = ev, 0

    def __call__(self, tree, seed):
        self.total += 1
        return self.ev(tree, seed)


def _reopt_job(args):
    profile, run, strategy, old_law = args
    from .common import CKPT_REF, TASK, GPUnitTask, law_from
    from app.modules.checkpoint.executor import CheckpointedExecutor
    from .tests_gp_checkpoint import FAIL_SEED0, _params
    d = dyn.build(PLANT["kind"], NEW_PLANT)

    def ev(tree, seed):
        a, s = d.simulate(tree.compile(), PLANT["reference"], PLANT["steps"], PLANT["dt"], 0.0, random.Random(seed))
        if len(a) < PLANT["steps"]:
            return 1e6
        return evaluate_cost(PLANT["cost_fn"], a, s, PLANT["reference"], PLANT["epsilon"], PLANT["dt"])[0]

    cnt = _Counter(ev)
    eng = GPEngine(gp_config(profile, GP_SEED0 + run), cnt, terminals_for(2))
    st = CheckpointedExecutor(_params(profile, dict(CKPT_REF), strategy, TASK["lg"], FAIL_SEED0 + run)).run(GPUnitTask(eng))
    new_text = str(eng.best)
    old_theta = _run_on(d, law_from(old_law))["theta"]
    return {"run": run, "strategy": strategy, "deploy_time": st["sim_time"], "failures": st["failures"],
            "evaluations_recomputed": max(0, cnt.total - eng.evaluations), "old_theta": old_theta,
            "new_theta": eng.best_cost, "old_law": str(law_from(old_law)), "new_law": new_text}


def gc_reopt(spec, profile, jobs):
    from .common import read_json
    gp_laws = [x["law"] for x in read_json(results_dir("GP-01") / "laws.json")["GP"]]
    runs = profile["gc_runs"]
    items = [(profile, r, s, gp_laws[r % len(gp_laws)]) for r in range(runs) for s in REOPT_STRATS]
    rows = pmap(_reopt_job, items, jobs)
    return reopt_summary(spec, rows, jobs)


LONG_HORIZON = 200.0      # vérification de la stabilité à long terme d'une loi (s)


def _long_term_ok(args):
    """Loi stable à long terme : erreur moyenne des 10 dernières secondes sur 200 s ≤ max(0,2 ; 3 × celle à 10 s)."""
    text, plant_params = args
    d = dyn.build(PLANT["kind"], plant_params)
    dt = PLANT["dt"]

    def tail_err(h):
        n = int(round(h / dt))
        out = d.run_scenario(parse(text).compile(), n, dt, reference=PLANT["reference"])
        if len(out["alpha"]) < n:
            return float("inf")
        last = out["alpha"][-int(round(10.0 / dt)):]
        return sum(abs(PLANT["reference"] - _alpha0(a)) for a in last) / len(last)
    e10, e_long = tail_err(10.0), tail_err(LONG_HORIZON)
    return e_long <= max(0.2, 3 * e10)


def reopt_summary(spec, rows, jobs):
    """Erreur de suivi appariée (même horizon) puis synthèse ; utilisable sur un data.csv existant."""
    runs = len({r["run"] for r in rows})
    by = {s: sorted((r for r in rows if r["strategy"] == s), key=lambda r: int(r["run"])) for s in REOPT_STRATS}
    res = pmap(_paired_excess, [(_to_parser(a["old_law"]), _to_parser(a["new_law"]), NEW_PLANT,
                                 float(a["deploy_time"]), float(b["deploy_time"]))
                                for a, b in zip(by["aucun"], by["young"])], jobs)
    stable = pmap(_long_term_ok, [(_to_parser(a["new_law"]), NEW_PLANT) for a in by["aucun"]], jobs)
    for a, b, e, ok in zip(by["aucun"], by["young"], res, stable):
        a["excess_iae"], b["excess_iae"] = e["excess_none"], e["excess_ckpt"]
        a["horizon"] = b["horizon"] = e["horizon"]
        a["new_law_long_term_ok"] = b["new_law_long_term_ok"] = ok
    write_csv(results_dir(spec.id) / "data.csv", by["aucun"] + by["young"])
    num = lambda rs, k: [float(r[k]) for r in rs]
    same = sum(a["new_law"] == b["new_law"] for a, b in zip(by["aucun"], by["young"]))
    old_t = [x for x in num(by["aucun"], "old_theta") if x < 1e5]
    new_t = num(by["aucun"], "new_theta")
    better = sum(n < o for o, n in zip(num(by["aucun"], "old_theta"), new_t))
    g_t = paired_gain(num(by["aucun"], "deploy_time"), num(by["young"], "deploy_time"))
    ok_idx = [i for i, a in enumerate(by["aucun"]) if a["new_law_long_term_ok"] in (True, "True")]
    st_rows = {s: [by[s][i] for i in ok_idx] for s in REOPT_STRATS}
    g_e = paired_gain(num(st_rows["aucun"], "excess_iae"), num(st_rows["young"], "excess_iae"))
    g_r = paired_gain(num(by["aucun"], "evaluations_recomputed"), num(by["young"], "evaluations_recomputed"))
    trows = [[s, fmt_ci(mean_ci(num(by[s], "deploy_time"))), f"{_p99(num(by[s], 'deploy_time')):.1f}",
              fmt_ci(mean_ci(num(by[s], "evaluations_recomputed")), 0), fmt_ci(mean_ci(num(st_rows[s], "excess_iae"))),
              f"{sorted(num(st_rows[s], 'excess_iae'))[len(ok_idx) // 2]:.2f}",
              f"{_p99(num(st_rows[s], 'excess_iae')):.1f}"] for s in REOPT_STRATS]
    md = (f"Procédé modifié : m = {NEW_PLANT['m']}, k = {NEW_PLANT['k']}, c = {NEW_PLANT['c']} (raideur doublée). "
          f"Ancienne loi = loi GP de GP-01 apprise sur le procédé nominal ; nouvelle loi = GP relancé sur le procédé "
          f"modifié, sur une CVM en panne (η = 0,05, {runs} runs appariés). Erreur de suivi supplémentaire = IAE avec "
          f"l'ancienne loi jusqu'au déploiement − IAE avec déploiement immédiat, sur le même horizon max(T) + "
          f"{SETTLE:.0f} s pour chaque paire.\n\n"
          f"θ sur le procédé modifié : ancienne loi {fmt_ci(mean_ci(old_t), 4)} "
          f"({runs - len(old_t)} divergences), nouvelle loi {fmt_ci(mean_ci(new_t), 4)} ; nouvelle loi meilleure "
          f"pour {better}/{runs} runs. Loi identique avec et sans checkpoint : {same}/{runs}.\n\n"
          + md_table(["Stratégie", "Temps jusqu'au déploiement (s)", "99ᵉ centile (s)", "Éval. recalculées",
                      "Erreur de suivi supplémentaire (IAE)ᵃ", "Médiane IAEᵃ", "99ᵉ centile IAEᵃ"], trows)
          + f"\n\nᵃ Sur les {len(ok_idx)} runs dont la nouvelle loi reste stable à long terme ({LONG_HORIZON:.0f} s). "
            f"{runs - len(ok_idx)} nouvelles lois, bonnes sur l'horizon d'optimisation de 10 s, dérivent sur "
            f"{LONG_HORIZON:.0f} s : les déployer dégrade la commande, avec ou sans checkpoint."
          + f"\n\nGains appariés du checkpoint : temps {_gain_txt(g_t)} ; évaluations recalculées {_gain_txt(g_r)} ; "
            f"erreur de suivi {_gain_txt(g_e)}.")
    return {"headline": f"après un changement du procédé : temps jusqu'à la nouvelle loi {_gain_txt(g_t)}, erreur de "
                        f"suivi {_gain_txt(g_e)} grâce au checkpoint ; loi identique {same}/{runs} ; "
                        f"{runs - len(ok_idx)} nouvelles lois instables à long terme",
            "verdict": "OK", "markdown": md,
            "plot": {"kind": "gc_reopt", "rows": [{"run": int(r["run"]), "strategy": r["strategy"],
                                                   "deploy_time": float(r["deploy_time"]),
                                                   "excess_iae": float(r["excess_iae"])}
                                                  for r in by["aucun"] + by["young"]]}}


def gc_reopt_from_data(spec, profile, jobs):
    """Recalcule la synthèse de GC-11 à partir d'un data.csv existant (sans relancer GP)."""
    from .common import law_from, read_json
    with open(results_dir(spec.id) / "data.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    gp_laws = [x["law"] for x in read_json(results_dir("GP-01") / "laws.json")["GP"]]
    for r in rows:
        if not r.get("old_law"):
            r["old_law"] = str(law_from(gp_laws[int(r["run"]) % len(gp_laws)]))
    return reopt_summary(spec, rows, jobs)
