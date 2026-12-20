"""Tests de réalisme et de comparaison : coût réel, rentabilité, autres stratégies, comparaison équitable.

GC-01  mesure réelle du coût de sauvegarde et de restauration de l'état GP (φc, ε réalistes) ;
CK-11  carte de rentabilité du checkpoint : taux de panne × durée de la tâche, jusqu'à des MTBF réalistes ;
CK-08  pannes non exponentielles (Weibull) : l'hypothèse de Young est-elle critique ?
GC-09  redondance : CVM de secours à chaud et réplication active, comparées au checkpoint ;
GP-06  comparaison équitable GP / PID : saturation identique, dérivée filtrée, GP initialisé avec un PID.
"""
import gzip
import json
import math
import os
import platform
import random
import statistics
import tempfile
import time
from dataclasses import replace

from app.modules.checkpoint import model
from app.modules.checkpoint.executor import CheckpointedExecutor
from app.modules.checkpoint.montecarlo import CounterTask
from app.modules.control_law import pid_tree, terminals_for
from app.modules.gp import GPEngine

from .common import (ARTICLE_LAWS, CKPT_REF, TASK, CountingEvaluator, ck_params, fmt_ci, fmt_gain, gp_config,
                     law_from, md_table, mean_ci, paired_gain, pmap, read_json, results_dir, run_gp,
                     scenario_metrics_for, theta_scenario, write_csv)
from .tests_checkpoint import STRATS, _agg, _interval, _times
from .tests_gp_checkpoint import FAIL_SEED0, GP_SEED0, _params

WORK = TASK["lg"] / TASK["mips"]


# ============================================================================ GC-01
def _measure_job(args):
    pop, gens, reps, seed = args
    ev = CountingEvaluator()
    engine = GPEngine(gp_config({"gp_pop": pop, "gp_generations": gens}, seed), ev, terminals_for(2))
    t0 = time.perf_counter()
    engine.initialize()
    t_init = time.perf_counter() - t0
    gen_times = []
    for _ in range(gens):
        if engine.done:
            break
        t0 = time.perf_counter()
        engine.step()
        gen_times.append(time.perf_counter() - t0)
    save_t, load_t, sizes, gz_sizes = [], [], [], []
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "checkpoint.json")
        for _ in range(reps):
            t0 = time.perf_counter()
            data = json.dumps(engine.snapshot()).encode("utf-8")
            with open(path, "wb") as f:              # écriture sur disque, comme une SVM locale
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
            save_t.append(time.perf_counter() - t0)
            sizes.append(len(data))
            gz_sizes.append(len(gzip.compress(data)))
            t0 = time.perf_counter()
            with open(path, "rb") as f:
                snap = json.loads(f.read().decode("utf-8"))
            engine.restore(snap)
            load_t.append(time.perf_counter() - t0)
    gen = statistics.median(gen_times) if gen_times else float("nan")
    size = statistics.median(sizes)
    return {"pop": pop, "seed": seed, "size_kb": size / 1024, "gzip_kb": statistics.median(gz_sizes) / 1024,
            "save_ms": 1000 * statistics.median(save_t), "restore_ms": 1000 * statistics.median(load_t),
            "init_ms": 1000 * t_init, "generation_ms": 1000 * gen,
            "save_over_generation": statistics.median(save_t) / gen if gen else None,
            # temps de transfert vers une SVM distante (taille / débit)
            "transfer_100mbit_ms": 1000 * size * 8 / 100e6, "transfer_1gbit_ms": 1000 * size * 8 / 1e9}


def gc_m1(spec, profile, jobs):
    pops = [20, 40, 100, 200, 400] if profile["gp_seeds"] >= 10 else [20, 40, 100]
    reps = 20 if profile["gp_seeds"] >= 10 else 5
    seeds = [GP_SEED0 + i for i in range(3)]
    # mesures de temps : en série, pour ne pas fausser les durées par la concurrence entre processus
    rows = [_measure_job((p, 5, reps, s)) for p in pops for s in seeds]
    write_csv(results_dir(spec.id) / "data.csv", rows)
    keys = ["size_kb", "gzip_kb", "save_ms", "restore_ms", "generation_ms", "save_over_generation",
            "transfer_100mbit_ms", "transfer_1gbit_ms"]
    stats = {p: {k: mean_ci([r[k] for r in rows if r["pop"] == p]) for k in keys} for p in pops}
    machine = f"{platform.system()} {platform.release()}, Python {platform.python_version()}, {os.cpu_count()} cœurs"
    table = md_table(["Population", "Taille (Ko)", "gzip (Ko)", "Sauvegarde (ms)", "Restauration (ms)",
                      "Une génération (ms)", "Transfert 100 Mbit/s (ms)", "Transfert 1 Gbit/s (ms)"],
                     [[p, fmt_ci(stats[p]["size_kb"], 1), fmt_ci(stats[p]["gzip_kb"], 1), fmt_ci(stats[p]["save_ms"], 2),
                       fmt_ci(stats[p]["restore_ms"], 2), fmt_ci(stats[p]["generation_ms"], 1),
                       fmt_ci(stats[p]["transfer_100mbit_ms"], 2), fmt_ci(stats[p]["transfer_1gbit_ms"], 2)]
                      for p in pops])
    s40 = stats[40]
    phi_real = (s40["save_ms"]["mean"] + s40["transfer_100mbit_ms"]["mean"]) / 1000
    return {"headline": f"population 40 : état de {s40['size_kb']['mean']:.1f} Ko, sauvegarde "
                        f"{s40['save_ms']['mean']:.2f} ms + transfert 100 Mbit/s {s40['transfer_100mbit_ms']['mean']:.2f} ms "
                        f"→ φc réaliste ≈ {1000 * phi_real:.1f} ms (0,5 s dans l'article)",
            "verdict": "OK", "phi_c_realistic_s": phi_real,
            "markdown": f"Machine : {machine}. Médiane de {reps} sauvegardes par mesure, 3 graines par population ; "
                        f"temps réels, donc propres à cette machine.\n\n{table}\n\n"
                        f"φc réaliste (population 40, disque local + transfert à 100 Mbit/s) : **{1000 * phi_real:.1f} ms**.",
            "plot": {"kind": "gc_m1", "stats": stats, "pops": pops}}


# ============================================================================ CK-11
MTBFS = [20, 60, 300, 1800, 3600, 21600, 86400]          # 20 s … 1 jour
WORKS = [30, 300, 1800, 3600, 21600, 86400]               # 30 s … 1 jour
PHIS = [0.01, 0.5, 5.0]
HUMAN = {20: "20 s", 30: "30 s", 60: "1 min", 300: "5 min", 1800: "30 min", 3600: "1 h", 21600: "6 h", 86400: "24 h"}


def _segment(length, eta, cost):
    """Temps attendu pour exécuter `length` secondes sans interruption, pannes exponentielles,
    chaque panne coûtant `cost` puis reprise au début du segment (formule exacte)."""
    x = eta * length
    if x > 700:
        return math.inf
    return math.expm1(x) * (1.0 / eta + cost)


def _map_cell(x_mtbf, w, phi_c, eps, delta):
    eta = 1.0 / x_mtbf
    none = _segment(w, eta, delta)
    i = model.optimal_interval(x_mtbf, phi_c)
    k = max(1, math.ceil(w / i))
    seg = w / k
    # p = 1 (restauration toujours réussie) : chaque segment est indépendant ; pas de sauvegarde finale
    ck = (k - 1) * _segment(seg + phi_c, eta, eps) + _segment(seg, eta, eps)
    gain = 100.0 if math.isinf(none) and math.isfinite(ck) else (100 * (none - ck) / none if math.isfinite(none) else None)
    return {"mtbf_s": x_mtbf, "work_s": w, "phi_c": phi_c, "eta": eta, "young_s": i, "segments": k,
            "H_none": none if math.isfinite(none) else None, "H_young": ck if math.isfinite(ck) else None,
            "gain_pct": gain, "overhead_no_failure_pct": 100 * (k - 1) * phi_c / w, "eta_w": eta * w}


def _verify_job(args):
    x_mtbf, w, phi_c, p, runs = args
    eta = 1.0 / x_mtbf
    i = model.optimal_interval(x_mtbf, phi_c)
    units = int(min(2000, max(60, 4 * math.ceil(w / i))))
    base = ck_params(eta=eta, phi_c=phi_c, p_rollback=p, unit_time=w / units, max_failures=100000)
    out = {}
    for name, prm in (("aucun", replace(base, enabled=False)), ("young", replace(base, interval=i))):
        ts = []
        for r in range(runs):
            try:
                ts.append(CheckpointedExecutor(replace(prm, seed=prm.seed + r)).run(CounterTask(units))["sim_time"])
            except RuntimeError:
                ts.append(None)
        out[name] = ts
    g = paired_gain(out["aucun"], out["young"])
    return {"mtbf_s": x_mtbf, "work_s": w, "phi_c": phi_c, "p": p, "units": units,
            "mc_none": mean_ci(out["aucun"])["mean"], "mc_young": mean_ci(out["young"])["mean"],
            "mc_gain_pct": g["gain_pct"], "mc_gain_ci95": g["ci95_pct"]}


def ck_r1(spec, profile, jobs):
    eps, delta = CKPT_REF["rollback_cost"], CKPT_REF["restart_cost"]
    rows = [_map_cell(x, w, pc, eps, delta) for pc in PHIS for x in MTBFS for w in WORKS]
    checks = [(20, 30), (60, 300), (300, 300), (300, 1800), (3600, 3600), (3600, 21600)]
    runs = max(30, profile["mc_sweep_runs"] // 10)
    ver = pmap(_verify_job, [(x, w, 0.5, p, runs) for x, w in checks for p in (1.0, 0.9)], jobs)
    for v in ver:
        cell = next(r for r in rows if r["mtbf_s"] == v["mtbf_s"] and r["work_s"] == v["work_s"] and r["phi_c"] == 0.5)
        v["model_gain_pct"] = cell["gain_pct"]
    write_csv(results_dir(spec.id) / "data.csv", rows)
    write_csv(results_dir(spec.id) / "verification_monte_carlo.csv", ver)

    def g(r):
        return "—" if r["gain_pct"] is None else f"{r['gain_pct']:.0f}"
    tables = []
    for pc in PHIS:
        tables.append(f"**φc = {pc} s** — gain (%) du checkpoint (Young, p = 1) par rapport à « sans checkpoint »\n\n"
                      + md_table(["MTBF \\ tâche"] + [HUMAN[w] for w in WORKS],
                                 [[HUMAN[x]] + [g(next(r for r in rows if r["mtbf_s"] == x and r["work_s"] == w
                                                       and r["phi_c"] == pc)) for w in WORKS] for x in MTBFS]))
    vt = md_table(["MTBF", "Tâche", "p", "Gain modèle (%)", "Gain Monte-Carlo (%)"],
                  [[HUMAN[v["mtbf_s"]], HUMAN[v["work_s"]], v["p"], f"{v['model_gain_pct']:.1f}",
                    f"{v['mc_gain_pct']:.1f} ± {v['mc_gain_ci95']:.1f}"] for v in ver])
    useful = [r for r in rows if r["phi_c"] == 0.5 and r["gain_pct"] is not None and r["gain_pct"] > 5]
    threshold = min(r["eta_w"] for r in useful) if useful else None
    return {"headline": f"avec φc = 0,5 s, le checkpoint fait gagner plus de 5 % dès que η·w ≥ {threshold:.2f} "
                        f"(tâche ≥ {threshold:.2f} × MTBF) ; pour une tâche de 30 s il faut un MTBF de moins de "
                        f"{30 / threshold:.0f} s" if threshold else "aucune zone de gain > 5 %",
            "verdict": "OK",
            "markdown": "Modèle exact pour des pannes exponentielles et p = 1 (chaque segment est indépendant), "
                        "sans sauvegarde finale. « — » : tâche impossible à terminer sans checkpoint.\n\n"
                        + "\n\n".join(tables) + "\n\nVérification par Monte-Carlo (φc = 0,5 s) :\n\n" + vt,
            "plot": {"kind": "ck_r1", "rows": rows, "mtbfs": MTBFS, "works": WORKS, "phis": PHIS,
                     "human": {str(k): v for k, v in HUMAN.items()}}}


# ============================================================================ CK-08
SHAPES = [0.5, 0.7, 1.0, 1.5, 2.0, 3.0]


def _weibull_job(args):
    c, strategy, runs, shape = args
    units = TASK["units"]
    p = ck_params(**c, unit_time=WORK / units, weibull_shape=shape)
    iv = _interval(strategy, c)
    p = replace(p, enabled=False) if strategy == "aucun" else replace(p, interval=iv)
    out = []
    for r in range(runs):
        try:
            st = CheckpointedExecutor(replace(p, seed=p.seed + r)).run(CounterTask(units))
            out.append({k: st[k] for k in ("sim_time", "lost_time", "checkpoint_time", "recovery_time", "checkpoints",
                                           "failures", "save_failures", "restore_failures", "rollbacks", "restarts")})
        except RuntimeError:
            out.append(None)
    return out


def ck_f7(spec, profile, jobs):
    c = dict(CKPT_REF)
    keys = [(k, s) for k in SHAPES for s in STRATS]
    res = dict(zip(keys, pmap(_weibull_job, [(c, s, profile["mc_sweep_runs"], k) for k, s in keys], jobs)))
    rows = []
    for k in SHAPES:
        base = res[(k, "aucun")]
        for s in STRATS:
            a = _agg(res[(k, s)])
            gn = paired_gain(_times(base), _times(res[(k, s)])) if s != "aucun" else None
            rows.append({"shape": k, "strategy": s, "time_mean": a["sim_time"]["mean"], "time_ci95": a["sim_time"]["ci95"],
                         "gain_pct": gn["gain_pct"] if gn else None, "gain_ci95": gn["ci95_pct"] if gn else None,
                         "failures": a["failures"]["mean"], "lost_time": a["lost_time"]["mean"], "aborted": a["aborted"]})
    write_csv(results_dir(spec.id) / "data.csv", rows)
    table = md_table(["Forme k", "Stratégie", "Temps ± IC95 (s)", "Gain (%)", "Pannes", "Travail perdu (s)"],
                     [[r["shape"], r["strategy"], f"{r['time_mean']:.2f} ± {r['time_ci95']:.2f}",
                       "—" if r["gain_pct"] is None else f"{r['gain_pct']:.1f} ± {r['gain_ci95']:.1f}",
                       f"{r['failures']:.2f}", f"{r['lost_time']:.2f}"] for r in rows])
    y = {r["shape"]: r for r in rows if r["strategy"] == "young"}
    return {"headline": "gain Young selon la forme des pannes (même MTBF de 20 s) : "
                        + " ; ".join(f"k={k} → {y[k]['gain_pct']:.1f} %" for k in (0.5, 1.0, 3.0)),
            "verdict": "OK",
            "markdown": "Loi de Weibull de même moyenne (MTBF = 1/η = 20 s). k = 1 : exponentielle (hypothèse de Young) ; "
                        "k < 1 : pannes groupées ; k > 1 : pannes d'usure, plus régulières.\n\n" + table,
            "plot": {"kind": "sweep", "rows": rows, "param": "shape", "label": "Forme k de la loi de Weibull",
                     "strategies": STRATS, "series": None}}


# ============================================================================ GC-09
REDUNDANCY = ["aucun", "young", "secours à chaud", "réplication active"]
FAILOVER_S, SYNC_S = 0.5, 0.01  # bascule vers la CVM de secours ; synchronisation de l'état par génération


def _redundancy_job(args):
    profile, run, strategy = args
    c = dict(CKPT_REF)
    cfg = gp_config(profile, GP_SEED0 + run)
    unit = TASK["lg"] / TASK["mips"] / (profile["gp_generations"] + 1)
    if strategy == "réplication active":
        # deux CVM exécutent la même optimisation ; pannes indépendantes ; la première qui termine l'emporte
        a = run_gp(cfg, _params(profile, c, "aucun", TASK["lg"], FAIL_SEED0 + run))
        b = run_gp(cfg, _params(profile, c, "aucun", TASK["lg"], FAIL_SEED0 + run + 100000))
        win = a if a["stats"]["sim_time"] <= b["stats"]["sim_time"] else b
        t = win["stats"]["sim_time"]
        return {"run": run, "strategy": strategy, "sim_time": t, "cvm_seconds": 2 * t,
                "evaluations_recomputed": win["evaluations_recomputed"], "failures": a["stats"]["failures"] + b["stats"]["failures"],
                "law": win["law_text"]}
    if strategy == "secours à chaud":
        # une CVM de secours reçoit l'état après chaque génération (coût SYNC_S) ; en cas de panne,
        # elle reprend en FAILOVER_S depuis la dernière génération ; restauration toujours réussie
        prm = replace(_params(profile, c, "génération", TASK["lg"], FAIL_SEED0 + run), phi_c=SYNC_S,
                      rollback_cost=FAILOVER_S, p_rollback=1.0, interval=unit)
        res = run_gp(cfg, prm)
        t = res["stats"]["sim_time"]
        return {"run": run, "strategy": strategy, "sim_time": t, "cvm_seconds": 2 * t,
                "evaluations_recomputed": res["evaluations_recomputed"], "failures": res["stats"]["failures"],
                "law": res["law_text"]}
    res = run_gp(cfg, _params(profile, c, strategy, TASK["lg"], FAIL_SEED0 + run))
    t = res["stats"]["sim_time"]
    return {"run": run, "strategy": strategy, "sim_time": t, "cvm_seconds": t,
            "evaluations_recomputed": res["evaluations_recomputed"], "failures": res["stats"]["failures"],
            "law": res["law_text"]}


def gc_f6(spec, profile, jobs):
    runs = profile["gc_runs"]
    rows = pmap(_redundancy_job, [(profile, r, s) for s in REDUNDANCY for r in range(runs)], jobs)
    write_csv(results_dir(spec.id) / "data.csv", rows)
    by = {s: sorted((r for r in rows if r["strategy"] == s), key=lambda r: r["run"]) for s in REDUNDANCY}
    agg = []
    for s in REDUNDANCY:
        rs = by[s]
        g = paired_gain([b["sim_time"] for b in by["aucun"]], [x["sim_time"] for x in rs]) if s != "aucun" else None
        agg.append({"strategy": s, "time": mean_ci([x["sim_time"] for x in rs]),
                    "cvm": mean_ci([x["cvm_seconds"] for x in rs]),
                    "recomputed": mean_ci([x["evaluations_recomputed"] for x in rs]), "gain_time": g,
                    "same_law": sum(x["law"] == y["law"] for x, y in zip(rs, by["aucun"])), "runs": len(rs)})
    resources = {"aucun": "1 CVM", "young": "1 CVM + stockage SVM", "secours à chaud": "2 CVM",
                 "réplication active": "2 CVM"}
    table = md_table(["Stratégie", "Ressources", "Temps ± IC95 (s)", "Gain en temps", "CVM·s consommées",
                      "Éval. recalculées", "Loi identique"],
                     [[a["strategy"], resources[a["strategy"]], fmt_ci(a["time"]), fmt_gain(a["gain_time"]),
                       fmt_ci(a["cvm"]), fmt_ci(a["recomputed"], 0), f"{a['same_law']}/{a['runs']}"] for a in agg])
    a = {x["strategy"]: x for x in agg}
    return {"headline": f"temps : Young {fmt_gain(a['young']['gain_time'])}, secours à chaud "
                        f"{fmt_gain(a['secours à chaud']['gain_time'])}, réplication {fmt_gain(a['réplication active']['gain_time'])} ; "
                        f"CVM·s : Young {a['young']['cvm']['mean']:.1f} contre {a['secours à chaud']['cvm']['mean']:.1f} "
                        f"(secours) et {a['réplication active']['cvm']['mean']:.1f} (réplication)",
            "verdict": "OK",
            "markdown": f"Secours à chaud : synchronisation de l'état à chaque génération ({SYNC_S * 1000:.0f} ms), "
                        f"bascule en {FAILOVER_S} s. Réplication active : deux CVM indépendantes, la première qui "
                        f"termine l'emporte. CVM·s = temps × nombre de CVM mobilisées.\n\n{table}",
            "plot": {"kind": "gc_f6", "agg": agg}}


# ============================================================================ GP-06
SAT = 3.72      # borne haute de la loi GP (21) : cos ∈ [−1, 1] et exp(sin) ≤ e → σ ≤ 1 + e ≈ 3,72
TF = 0.1        # constante de temps du filtre de dérivée (s)
N6_KEYS = ["theta", "iae", "overshoot", "steady_error", "energy", "chatter_noise", "energy_noise"]


def _de(cost, bounds, pop, iters, seed):
    """Évolution différentielle DE/rand/1/bin (F = 0,7, CR = 0,9), comme PID-DE."""
    rng = random.Random(seed)
    xs = [[rng.uniform(lo, hi) for lo, hi in bounds] for _ in range(pop)]
    fs = [cost(x) for x in xs]
    for _ in range(iters):
        for i in range(pop):
            a, b, c = rng.sample([j for j in range(pop) if j != i], 3)
            jr = rng.randrange(len(bounds))
            y = [min(max(xs[a][d] + 0.7 * (xs[b][d] - xs[c][d]), lo), hi) if (rng.random() < 0.9 or d == jr) else xs[i][d]
                 for d, (lo, hi) in enumerate(bounds)]
            fy = cost(y)
            if fy <= fs[i]:
                xs[i], fs[i] = y, fy
    k = min(range(pop), key=lambda i: fs[i])
    return xs[k], fs[k]


def _n6_pid_job(args):
    profile, seed, filtered = args
    tf = TF if filtered else 0.0
    x, f = _de(lambda g: theta_scenario(pid_tree(*g), SAT, tf), [(0, 20), (0, 10), (0, 5)],
               profile["de_pop"], profile["de_iterations"], seed)
    return {"seed": seed, "law": pid_tree(*x).to_dict(), "theta": f}


def _n6_gp_seeded_job(args):
    profile, seed = args
    ev = CountingEvaluator()
    engine = GPEngine(gp_config(profile, seed), ev, terminals_for(2), seed_trees=[ARTICLE_LAWS["PID-DE article"]])
    while not engine.done:
        engine.step() if engine.population else engine.initialize()
    return {"seed": seed, "law": engine.best.to_dict(), "theta": engine.best_cost}


def _n6_metrics_job(args):
    group, label, law, sat, tf, noise_seeds = args
    tree = law_from(law)
    sc = {"duration": 10.0, "sigma_limit": sat, "deriv_filter": tf}
    m, _ = scenario_metrics_for(tree, sc)
    noisy = [scenario_metrics_for(tree, {**sc, "noise": 0.1}, seed=s)[0] for s in range(noise_seeds)]
    return {"group": group, "law": label, "theta": theta_scenario(tree, sat, tf), "iae": m["iae"],
            "overshoot": m["overshoot"], "steady_error": m["steady_error"], "energy": m["energy"],
            "chatter_noise": mean_ci([x["chatter"] for x in noisy])["mean"],
            "energy_noise": mean_ci([x["energy"] for x in noisy])["mean"], "expression": str(tree)}


GROUPS_N6 = ["PID-DE (article, non saturé)", f"PID-DE saturé ±{SAT}", f"PID-DE saturé ±{SAT} + dérivée filtrée",
             "GP", "GP initialisé avec PID-DE"]


def gp_n6(spec, profile, jobs):
    seeds = [GP_SEED0 + i for i in range(profile["gp_seeds"])]
    sat = pmap(_n6_pid_job, [(profile, s, False) for s in seeds], jobs)
    satf = pmap(_n6_pid_job, [(profile, s, True) for s in seeds], jobs)
    seeded = pmap(_n6_gp_seeded_job, [(profile, s) for s in seeds], jobs)
    gp = read_json(results_dir("GP-01") / "laws.json")["GP"]
    ns = profile["noise_seeds"]
    items = [(GROUPS_N6[0], "PID-DE article", ARTICLE_LAWS["PID-DE article"].to_dict(), None, 0.0, ns)]
    items += [(GROUPS_N6[1], f"graine {x['seed']}", x["law"], SAT, 0.0, ns) for x in sat]
    items += [(GROUPS_N6[2], f"graine {x['seed']}", x["law"], SAT, TF, ns) for x in satf]
    items += [(GROUPS_N6[3], f"graine {x['seed']}", x["law"], None, 0.0, ns) for x in gp]
    items += [(GROUPS_N6[4], f"graine {x['seed']}", x["law"], None, 0.0, ns) for x in seeded]
    rows = pmap(_n6_metrics_job, items, jobs)
    write_csv(results_dir(spec.id) / "data.csv", rows)
    stats = {g: {k: mean_ci([r[k] for r in rows if r["group"] == g]) for k in N6_KEYS} for g in GROUPS_N6}
    labels = {"theta": "θ", "iae": "IAE", "overshoot": "Dépassement (%)", "steady_error": "Erreur finale",
              "energy": "Énergie", "chatter_noise": "Chatter (bruit 0,1)", "energy_noise": "Énergie (bruit 0,1)"}
    table = md_table(["Loi"] + list(labels.values()),
                     [[g] + [fmt_ci(stats[g][k], 4 if k in ("theta", "steady_error") else 2) for k in labels] for g in GROUPS_N6])
    seeded_best = sum(r["theta"] <= stats[GROUPS_N6[0]]["theta"]["mean"] + 1e-12 for r in rows if r["group"] == GROUPS_N6[4])
    return {"headline": f"θ : GP initialisé avec PID-DE {fmt_ci(stats[GROUPS_N6[4]]['theta'], 4)} "
                        f"(≤ PID-DE pour {seeded_best}/{len(seeds)} graines) ; chatter sous bruit : PID-DE "
                        f"{stats[GROUPS_N6[0]]['chatter_noise']['mean']:.0f} → {stats[GROUPS_N6[2]]['chatter_noise']['mean']:.0f} "
                        f"(saturé + filtré), GP {stats['GP']['chatter_noise']['mean']:.0f}",
            "verdict": "OK",
            "markdown": f"Saturation ±{SAT} : borne de la loi GP (21). Dérivée filtrée : passe-bas du 1er ordre, "
                        f"constante de temps {TF} s. Les PID saturés sont ré-optimisés par évolution différentielle "
                        f"dans ces conditions. Bruit de mesure 0,1 : moyenne sur {ns} graines.\n\n{table}",
            "plot": {"kind": "bars", "stats": stats, "groups": GROUPS_N6,
                     "metrics": ["theta", "steady_error", "chatter_noise", "energy_noise"]}}
