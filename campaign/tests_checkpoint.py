"""Tests du domaine CK : checkpointing de la tâche de calcul générique (60 000 MI, 2 000 MIPS, 60 unités).

Monte-Carlo de l'Algorithme 3 : le run r utilise la graine 7 + r pour toutes les stratégies
(nombres aléatoires communs), ce qui permet des gains appariés.
"""
import math
from dataclasses import replace

from app.modules.checkpoint import model
from app.modules.checkpoint.executor import CheckpointedExecutor
from app.modules.checkpoint.montecarlo import CounterTask

from .common import (CKPT_REF, TASK, ck_params, fmt_ci, fmt_gain, md_table, mean_ci, paired_gain, pmap,
                     results_dir, write_csv)

WORK = TASK["lg"] / TASK["mips"]
STAT_KEYS = ["sim_time", "lost_time", "checkpoint_time", "recovery_time", "checkpoints", "failures",
             "save_failures", "restore_failures", "rollbacks", "restarts"]


def _args(c):
    return (c["eta"], c["phi_c"], c["p_rollback"], c["rollback_cost"], c["restart_cost"])


def _interval(strategy, c, work=WORK):
    if strategy == "aucun":
        return None
    if strategy == "young":
        return model.optimal_interval(1 / c["eta"], c["phi_c"]) if c["eta"] > 0 else math.inf
    if strategy == "K*":
        return work / model.optimal_k(work, *_args(c))[0]
    return float(strategy)  # intervalle numérique


def _mc_job(args):
    """Monte-Carlo d'une configuration et d'une stratégie : liste des statistiques par run."""
    c, strategy, runs, units = args
    unit = WORK / units
    interval = _interval(strategy, c)
    p = ck_params(**c, unit_time=unit)
    if strategy == "aucun":
        p = replace(p, enabled=False)
    elif interval is not None:
        p = replace(p, interval=interval if math.isfinite(interval) else None)
        if not math.isfinite(interval):
            p = replace(p, enabled=False)
    out = []
    for r in range(runs):
        try:
            st = CheckpointedExecutor(replace(p, seed=p.seed + r)).run(CounterTask(units))
            out.append({k: st[k] for k in STAT_KEYS})
        except RuntimeError:
            out.append(None)
    return out


def _agg(runs):
    ok = [r for r in runs if r]
    agg = {k: mean_ci([r[k] for r in ok]) for k in STAT_KEYS}
    agg["aborted"] = len(runs) - len(ok)
    attempts = sum(r["checkpoints"] + r["save_failures"] for r in ok)
    agg["save_loss_share"] = 100 * sum(r["save_failures"] for r in ok) / attempts if attempts else 0.0
    return agg


def _times(runs):
    return [r["sim_time"] if r else None for r in runs]


def _sweep(configs, strategies, runs, jobs, units=TASK["units"]):
    """Exécute toutes les (configuration, stratégie) ; retourne {(i, stratégie): runs}."""
    keys = [(i, s) for i in range(len(configs)) for s in strategies]
    res = pmap(_mc_job, [(configs[i], s, runs, units) for i, s in keys], jobs)
    return dict(zip(keys, res))


def _rows(configs, strategies, res, extra=lambda c: {}):
    rows = []
    for i, c in enumerate(configs):
        base = res.get((i, "aucun"))
        for s in strategies:
            a = _agg(res[(i, s)])
            g = paired_gain(_times(base), _times(res[(i, s)])) if base and s != "aucun" else None
            iv = _interval(s, c)
            rows.append({**c, **extra(c), "strategy": s,
                         "interval": None if iv is None or not math.isfinite(iv) else round(iv, 3),
                         "time_mean": a["sim_time"]["mean"], "time_ci95": a["sim_time"]["ci95"],
                         "gain_pct": g["gain_pct"] if g else None, "gain_ci95": g["ci95_pct"] if g else None,
                         "lost_time": a["lost_time"]["mean"], "checkpoint_time": a["checkpoint_time"]["mean"],
                         "recovery_time": a["recovery_time"]["mean"], "checkpoints": a["checkpoints"]["mean"],
                         "failures": a["failures"]["mean"], "save_failures": a["save_failures"]["mean"],
                         "save_loss_share_pct": a["save_loss_share"],
                         "restore_failures": a["restore_failures"]["mean"], "restarts": a["restarts"]["mean"],
                         "aborted": a["aborted"]})
    return rows


def _model_cols(c):
    k, h = model.optimal_k(WORK, *_args(c))
    kb, _ = model.best_strategy(WORK, *_args(c))
    return {"K_opt": k, "H_Kopt": h, "H_none": model.expected_time_without_checkpoint(WORK, c["eta"], c["restart_cost"]),
            "model_choice": "sans checkpoint" if kb == 0 else f"K={kb}"}


def _table(rows, cols, labels):
    def cell(r, k):
        v = r.get(k)
        if k == "time":
            return f"{r['time_mean']:.2f} ± {r['time_ci95']:.2f}" if r["time_mean"] is not None else "—"
        if k == "gain":
            return f"{r['gain_pct']:.1f} ± {r['gain_ci95']:.1f}" if r.get("gain_pct") is not None else "—"
        if isinstance(v, float):
            return f"{v:.3g}"
        return "—" if v is None else v
    return md_table(labels, [[cell(r, k) for k in cols] for r in rows])


STRATS = ["aucun", "young", "K*"]


# ---------------------------------------------------------------------------- CK-01
def ck_n1(spec, profile, jobs):
    rows = []
    for phi_c in [0.1, 0.5, 1.0, 2.0, 5.0]:
        for interval in [1.0, 2.0, 5.0, 10.0, 15.0]:
            p = ck_params(eta=0.0, phi_c=phi_c, interval=interval, unit_time=WORK / TASK["units"])
            st = CheckpointedExecutor(p).run(CounterTask(TASK["units"]))
            rows.append({"phi_c": phi_c, "interval": interval, "checkpoints": st["checkpoints"],
                         "sim_time": st["sim_time"], "overhead_pct": 100 * (st["sim_time"] - WORK) / WORK})
    write_csv(results_dir(spec.id) / "data.csv", rows)
    worst = max(rows, key=lambda r: r["overhead_pct"])
    ref = next(r for r in rows if r["phi_c"] == 0.5 and r["interval"] == 5.0)
    return {"headline": f"sans panne, φc = 0,5 et I = 5 s coûtent {ref['overhead_pct']:.1f} % ; "
                        f"pire cas {worst['overhead_pct']:.0f} % (φc = {worst['phi_c']}, I = {worst['interval']} s)",
            "verdict": "OK",
            "markdown": md_table(["φc (s)", "I (s)", "Checkpoints", "Temps (s)", "Surcoût (%)"],
                                 [[r["phi_c"], r["interval"], r["checkpoints"], f"{r['sim_time']:.1f}",
                                   f"{r['overhead_pct']:.1f}"] for r in rows]),
            "plot": {"kind": "ck_n1", "rows": rows}}


# ---------------------------------------------------------------------------- CK-02
SWEEP_I = [0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 15.0, 20.0, 29.0]


def ck_f1(spec, profile, jobs):
    c = dict(CKPT_REF)
    res = _sweep([c], STRATS + [str(i) for i in SWEEP_I], profile["mc_runs"], jobs)
    rows = _rows([c], STRATS + [str(i) for i in SWEEP_I], res, _model_cols)
    write_csv(results_dir(spec.id) / "data.csv", rows)
    main = [r for r in rows if r["strategy"] in STRATS]
    curve = [{"interval": float(r["strategy"]), "time": r["time_mean"], "ci": r["time_ci95"]}
             for r in rows if r["strategy"] not in STRATS]
    model_curve = [{"interval": WORK / k, "H": model.expected_completion_time(WORK, k, *_args(c))}
                   for k in range(1, 61)]
    best_i = min(curve, key=lambda x: x["time"])
    yg = next(r for r in main if r["strategy"] == "young")
    return {"headline": f"gain Young {yg['gain_pct']:.1f} ± {yg['gain_ci95']:.1f} % ; meilleur intervalle simulé "
                        f"≈ {best_i['interval']} s (Young {yg['interval']} s)",
            "verdict": "OK",
            "markdown": _table(main, ["strategy", "interval", "time", "gain", "lost_time", "checkpoint_time",
                                      "recovery_time", "failures", "restarts"],
                               ["Stratégie", "I (s)", "Temps ± IC95 (s)", "Gain (%)", "Perdu (s)", "Sauvegardes (s)",
                                "Reprises (s)", "Pannes", "Redémarrages"])
                        + f"\n\nModèle : K* = {main[0]['K_opt']}, H(K*) = {main[0]['H_Kopt']:.2f} s, "
                          f"H sans checkpoint = {main[0]['H_none']:.2f} s.",
            "plot": {"kind": "ck_f1", "main": main, "curve": curve, "model_curve": model_curve,
                     "young": yg["interval"]}}


# ---------------------------------------------------------------------------- balayages génériques
def _sweep_test(spec, profile, jobs, param, values, label, fixed=None, strategies=STRATS, runs_key="mc_sweep_runs"):
    configs = [{**CKPT_REF, **(fixed or {}), param: v} for v in values]
    res = _sweep(configs, strategies, profile[runs_key], jobs)
    rows = _rows(configs, strategies, res, _model_cols)
    write_csv(results_dir(spec.id) / "data.csv", rows)
    return rows


def _sweep_summary(rows, param, label, strategies=STRATS, series=None):
    table = _table(rows, [param, "strategy", "time", "gain", "H_Kopt", "model_choice", "restore_failures",
                          "save_failures"],
                   [label, "Stratégie", "Temps ± IC95 (s)", "Gain (%)", "H(K*) (s)", "Choix du modèle",
                    "Restaurations échouées", "Sauvegardes interrompues"])
    return table, {"kind": "sweep", "rows": rows, "param": param, "label": label,
                   "strategies": strategies, "series": series}


def ck_f2(spec, profile, jobs):
    values = [0.0, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2]
    rows = _sweep_test(spec, profile, jobs, "eta", values, "η (s⁻¹)")
    table, plot = _sweep_summary(rows, "eta", "η (s⁻¹)")
    g = {r["eta"]: r for r in rows if r["strategy"] == "young"}
    return {"headline": f"gain Young : {g[0.01]['gain_pct']:.1f} % à η = 0,01 ; {g[0.05]['gain_pct']:.1f} % à 0,05 ; "
                        f"{g[0.2]['gain_pct']:.1f} % à 0,2", "verdict": "OK", "markdown": table, "plot": plot}


def ck_f3(spec, profile, jobs):
    values = [0.1, 0.5, 1.0, 2.0, 5.0, 10.0]
    configs = [{**CKPT_REF, "eta": eta, "phi_c": v} for eta in (0.01, 0.05) for v in values]
    res = _sweep(configs, STRATS, profile["mc_sweep_runs"], jobs)
    rows = _rows(configs, STRATS, res, _model_cols)
    write_csv(results_dir(spec.id) / "data.csv", rows)
    table = _table(rows, ["eta", "phi_c", "strategy", "time", "gain", "H_Kopt", "H_none", "model_choice"],
                   ["η", "φc (s)", "Stratégie", "Temps ± IC95 (s)", "Gain (%)", "H(K*)", "H sans ckpt", "Choix du modèle"])
    wrong = [r for r in rows if r["strategy"] == "K*" and r["gain_pct"] is not None and r["gain_pct"] < 0
             and r["model_choice"] != "sans checkpoint"]
    return {"headline": f"le modèle avec option K = 0 conseille « sans checkpoint » pour "
                        f"{sum(r['model_choice'] == 'sans checkpoint' for r in rows if r['strategy'] == 'K*')} "
                        f"configurations ; K* perdant non détecté : {len(wrong)}",
            "verdict": "OK", "markdown": table,
            "plot": {"kind": "sweep", "rows": rows, "param": "phi_c", "label": "φc (s)", "strategies": STRATS,
                     "series": "eta"}}


def ck_f4(spec, profile, jobs):
    values = [0.0, 0.25, 0.5, 0.75, 0.9, 1.0]
    rows = _sweep_test(spec, profile, jobs, "p_rollback", values, "p")
    table, plot = _sweep_summary(rows, "p_rollback", "p (restauration réussie)")
    k = {r["p_rollback"]: r for r in rows if r["strategy"] == "K*"}
    return {"headline": f"gain φ/K* : {k[0.0]['gain_pct']:.1f} % à p = 0 ; {k[0.5]['gain_pct']:.1f} % à p = 0,5 ; "
                        f"{k[1.0]['gain_pct']:.1f} % à p = 1 ; écart modèle à p = 0 : "
                        f"{k[0.0]['H_Kopt'] - k[0.0]['time_mean']:+.1f} s", "verdict": "OK", "markdown": table, "plot": plot}


def ck_f5(spec, profile, jobs):
    configs = [{**CKPT_REF, "rollback_cost": e} for e in [0.1, 0.5, 1.0, 2.0, 5.0]] + \
              [{**CKPT_REF, "restart_cost": d} for d in [0.5, 1.0, 5.0, 10.0]]
    strategies = ["aucun", "young"]
    res = _sweep(configs, strategies, profile["mc_sweep_runs"], jobs)
    rows = _rows(configs, strategies, res, _model_cols)
    write_csv(results_dir(spec.id) / "data.csv", rows)
    table = _table(rows, ["rollback_cost", "restart_cost", "strategy", "time", "gain"],
                   ["ε (s)", "δ (s)", "Stratégie", "Temps ± IC95 (s)", "Gain (%)"])
    y = [r for r in rows if r["strategy"] == "young"]
    return {"headline": f"gain Young entre {min(r['gain_pct'] for r in y):.1f} et {max(r['gain_pct'] for r in y):.1f} % "
                        f"selon ε et δ", "verdict": "OK", "markdown": table,
            "plot": {"kind": "ck_f5", "rows": rows}}


def ck_f6(spec, profile, jobs):
    configs = [{**CKPT_REF, "eta": eta, "phi_c": pc} for eta in (0.02, 0.05, 0.1) for pc in (0.5, 1.0, 2.0, 5.0, 10.0)]
    res = _sweep(configs, ["aucun", "young"], profile["mc_sweep_runs"], jobs)
    rows = _rows(configs, ["aucun", "young"], res, _model_cols)
    write_csv(results_dir(spec.id) / "data.csv", rows)
    y = [r for r in rows if r["strategy"] == "young"]
    table = _table(y, ["eta", "phi_c", "time", "gain", "checkpoints", "save_failures", "save_loss_share_pct"],
                   ["η", "φc (s)", "Temps ± IC95 (s)", "Gain (%)", "Sauvegardes réussies", "Sauvegardes interrompues",
                    "Part perdue (%)"])
    worst = max(y, key=lambda r: r["save_loss_share_pct"])
    return {"headline": f"jusqu'à {worst['save_loss_share_pct']:.0f} % des sauvegardes perdues "
                        f"(η = {worst['eta']}, φc = {worst['phi_c']} s)", "verdict": "OK", "markdown": table,
            "plot": {"kind": "ck_f6", "rows": y}}


# ---------------------------------------------------------------------------- CK-10
def ck_v1(spec, profile, jobs):
    configs = [{**CKPT_REF, "eta": eta, "p_rollback": p} for eta in (0.005, 0.01, 0.02, 0.05, 0.1)
               for p in (0.0, 0.5, 0.9, 1.0)]
    res = _sweep(configs, ["K*"], profile["mc_sweep_runs"], jobs)
    rows = _rows(configs, ["K*"], res, _model_cols)
    for r in rows:
        r["model_error_pct"] = 100 * (r["H_Kopt"] - r["time_mean"]) / r["time_mean"]
    write_csv(results_dir(spec.id) / "data.csv", rows)
    table = _table(rows, ["eta", "p_rollback", "H_Kopt", "time", "model_error_pct"],
                   ["η", "p", "H(K*) (s)", "Monte-Carlo ± IC95 (s)", "Écart (%)"])
    worst = max(rows, key=lambda r: abs(r["model_error_pct"]))
    ok = [r for r in rows if abs(r["model_error_pct"]) <= 10]
    return {"headline": f"écart ≤ 10 % pour {len(ok)}/{len(rows)} configurations ; pire écart "
                        f"{worst['model_error_pct']:+.0f} % (η = {worst['eta']}, p = {worst['p_rollback']})",
            "verdict": "OK", "markdown": table, "plot": {"kind": "ck_v1", "rows": rows}}


# ---------------------------------------------------------------------------- CK-09
def ck_v2(spec, profile, jobs):
    unit_counts = [15, 30, 60, 120, 240]
    rows = []
    for units in unit_counts:
        res = _sweep([dict(CKPT_REF)], STRATS, profile["mc_sweep_runs"], jobs, units=units)
        rows += _rows([dict(CKPT_REF)], STRATS, res, lambda c, u=units: {"units": u, "unit_time": WORK / u})
    write_csv(results_dir(spec.id) / "data.csv", rows)
    table = _table(rows, ["units", "unit_time", "strategy", "time", "gain"],
                   ["Unités", "Durée d'une unité (s)", "Stratégie", "Temps ± IC95 (s)", "Gain (%)"])
    y = {r["units"]: r for r in rows if r["strategy"] == "young"}
    return {"headline": f"temps Young de {y[15]['time_mean']:.1f} s (15 unités) à {y[240]['time_mean']:.1f} s (240 unités)",
            "verdict": "OK", "markdown": table,
            "plot": {"kind": "sweep", "rows": rows, "param": "units", "label": "Nombre d'unités de calcul",
                     "strategies": STRATS, "series": None}}
