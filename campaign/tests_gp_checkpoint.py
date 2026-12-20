"""Tests du domaine GC : GP exécuté sous l'exécuteur checkpointé (couple GP + checkpointing).

Chaque run r utilise la graine GP 43 + r et la graine de pannes 7 + r pour toutes les stratégies.
Une unité de travail = l'initialisation puis une génération ; sa durée simulée vaut
(lg / mips) / (générations max + 1), comme dans le module experiments.

Stratégies : « aucun » (une panne relance GP depuis le début), « young » (intervalle √(2φc/η)),
« génération » (une sauvegarde après chaque génération).
"""
from dataclasses import replace

from .common import (CKPT_REF, TASK, ck_params, fmt_ci, fmt_gain, gp_config, md_table, mean_ci, paired_gain,
                     pmap, results_dir, run_gp, write_csv)

GP_SEED0, FAIL_SEED0 = 43, 7
STRATEGIES = ["aucun", "young", "génération"]


def _params(profile, c, strategy, lg, fail_seed):
    gens = profile["gp_generations"]
    unit = lg / TASK["mips"] / (gens + 1)
    p = ck_params(**c, unit_time=unit, seed=fail_seed)
    if strategy == "aucun":
        return replace(p, enabled=False)
    if strategy == "génération":
        return replace(p, interval=unit)
    if strategy == "young":
        return replace(p, interval=None) if c["eta"] > 0 else replace(p, enabled=False)
    return replace(p, interval=float(strategy))


def _job(args):
    profile, c, strategy, run, lg, no_stagnation = args
    over = {"stagnation_generations": 1000} if no_stagnation else {}
    cfg = gp_config(profile, GP_SEED0 + run, **over)
    res = run_gp(cfg, _params(profile, c, strategy, lg, FAIL_SEED0 + run))
    st = res["stats"]
    return {"run": run, "strategy": strategy, **{k: c[k] for k in ("eta", "phi_c", "p_rollback")}, "lg": lg,
            "sim_time": st["sim_time"], "useful_time": st["useful_time"], "lost_time": st["lost_time"],
            "checkpoint_time": st["checkpoint_time"], "recovery_time": st["recovery_time"],
            "checkpoints": st["checkpoints"], "failures": st["failures"], "save_failures": st["save_failures"],
            "restore_failures": st["restore_failures"], "rollbacks": st["rollbacks"], "restarts": st["restarts"],
            "evaluations_total": res["evaluations_total"], "evaluations_useful": res["evaluations_useful"],
            "evaluations_recomputed": res["evaluations_recomputed"], "theta": res["theta"],
            "law": res["law_text"], "generations": res["generations"]}


def _reference_job(args):
    """GP sans panne ni checkpoint : loi, θ et temps CVM que les stratégies sous pannes doivent retrouver."""
    profile, run, lg, no_stagnation = args
    over = {"stagnation_generations": 1000} if no_stagnation else {}
    cfg = gp_config(profile, GP_SEED0 + run, **over)
    res = run_gp(cfg, _params(profile, {**CKPT_REF, "eta": 0.0}, "aucun", lg, FAIL_SEED0 + run))
    return {"run": run, "law": res["law_text"], "theta": res["theta"], "sim_time": res["stats"]["sim_time"]}


def _campaign(profile, configs, strategies, runs, jobs, lg=TASK["lg"], no_stagnation=False):
    items = [(profile, c, s, r, lg, no_stagnation) for c in configs for s in strategies for r in range(runs)]
    rows = pmap(_job, items, jobs)
    refs = {x["run"]: x for x in pmap(_reference_job, [(profile, r, lg, no_stagnation) for r in range(runs)], jobs)}
    for r in rows:
        ref = refs[r["run"]]
        r["same_law"] = r["law"] == ref["law"]
        r["same_theta"] = r["theta"] == ref["theta"]
        r["time_without_failure"] = ref["sim_time"]
    return rows, refs


def _aggregate(rows, key_fields):
    groups = {}
    for r in rows:
        groups.setdefault(tuple(r[k] for k in key_fields), []).append(r)
    out = []
    for key, rs in groups.items():
        rs = sorted(rs, key=lambda x: x["run"])
        base = sorted(groups.get(key[:-1] + ("aucun",), []), key=lambda x: x["run"]) \
            if key_fields[-1] == "strategy" else []
        g_t = paired_gain([b["sim_time"] for b in base], [x["sim_time"] for x in rs]) if base and key[-1] != "aucun" else None
        g_e = paired_gain([b["evaluations_recomputed"] for b in base], [x["evaluations_recomputed"] for x in rs]) \
            if base and key[-1] != "aucun" else None
        out.append({**dict(zip(key_fields, key)),
                    "time": mean_ci([x["sim_time"] for x in rs]),
                    "recomputed": mean_ci([x["evaluations_recomputed"] for x in rs]),
                    "lost": mean_ci([x["lost_time"] for x in rs]),
                    "checkpoints": mean_ci([x["checkpoints"] for x in rs]),
                    "failures": mean_ci([x["failures"] for x in rs]),
                    "save_failures": mean_ci([x["save_failures"] for x in rs]),
                    "restore_failures": mean_ci([x["restore_failures"] for x in rs]),
                    "slower_share_pct": (100 * sum(x["sim_time"] > b["sim_time"] for x, b in zip(rs, base)) / len(rs))
                    if base and key[-1] != "aucun" else None,
                    "gain_time": g_t, "gain_recomputed": g_e,
                    "same_law": sum(x["same_law"] for x in rs), "runs": len(rs)})
    return out


def _table(agg, first_cols):
    head = [c[1] for c in first_cols] + ["Temps CVM ± IC95 (s)", "Gain temps", "Éval. recalculées",
                                         "Gain recalculs", "Plus lent que « aucun »", "Loi identique"]
    body = []
    for a in agg:
        body.append([a[c[0]] for c in first_cols] + [
            fmt_ci(a["time"]), fmt_gain(a["gain_time"]), fmt_ci(a["recomputed"], 0), fmt_gain(a["gain_recomputed"]),
            "—" if a["slower_share_pct"] is None else f"{a['slower_share_pct']:.0f} % des runs",
            f"{a['same_law']}/{a['runs']}"])
    return md_table(head, body)


# ---------------------------------------------------------------------------- GC-02
def gc_n1(spec, profile, jobs):
    runs = profile["gp_seeds"]
    c = {**CKPT_REF, "eta": 0.0}
    strategies = ["aucun", "génération", "5.0"]
    rows, _ = _campaign(profile, [c], strategies, runs, jobs)
    write_csv(results_dir(spec.id) / "data.csv", rows)
    agg = _aggregate(rows, ["strategy"])
    base = {r["run"]: r["sim_time"] for r in rows if r["strategy"] == "aucun"}
    for a in agg:
        rs = [r for r in rows if r["strategy"] == a["strategy"]]
        a["overhead_pct"] = mean_ci([100 * (r["sim_time"] - base[r["run"]]) / base[r["run"]] for r in rs])
    labels = {"aucun": "aucun", "génération": "une sauvegarde par génération", "5.0": "toutes les 5 s"}
    table = md_table(["Stratégie", "Temps CVM ± IC95 (s)", "Checkpoints", "Surcoût (%)", "Loi identique"],
                     [[labels[a["strategy"]], fmt_ci(a["time"]), fmt_ci(a["checkpoints"], 1),
                       fmt_ci(a["overhead_pct"], 1), f"{a['same_law']}/{a['runs']}"] for a in agg])
    gen = next(a for a in agg if a["strategy"] == "génération")
    ok = all(a["same_law"] == a["runs"] for a in agg)
    return {"headline": f"sans panne, une sauvegarde par génération coûte {fmt_ci(gen['overhead_pct'], 1)} % ; "
                        f"loi identique : {'oui' if ok else 'NON'}",
            "verdict": "RÉUSSI" if ok else "ÉCHOUÉ", "markdown": table,
            "plot": {"kind": "gc_bars", "agg": agg, "labels": labels, "metric": "overhead_pct",
                     "ylabel": "Surcoût sans panne (%)"}}


# ---------------------------------------------------------------------------- GC-04
def gc_f1(spec, profile, jobs):
    runs = profile["gc_runs"]
    rows, refs = _campaign(profile, [dict(CKPT_REF)], STRATEGIES, runs, jobs)
    write_csv(results_dir(spec.id) / "data.csv", rows)
    agg = _aggregate(rows, ["strategy"])
    ref_time = mean_ci([x["sim_time"] for x in refs.values()])
    young = next(a for a in agg if a["strategy"] == "young")
    gen = next(a for a in agg if a["strategy"] == "génération")
    table = _table(agg, [("strategy", "Stratégie")])
    return {"headline": f"Young : temps {fmt_gain(young['gain_time'])}, recalculs {fmt_gain(young['gain_recomputed'])} ; "
                        f"par génération : temps {fmt_gain(gen['gain_time'])} ({runs} runs)",
            "verdict": "OK",
            "markdown": f"Temps sans panne : {fmt_ci(ref_time)} s.\n\n{table}\n\n"
                        "Valeurs annoncées dans l'abstract actuel : 56,73 % (temps) et 92,34 % (recalculs), sur 12 runs.",
            "plot": {"kind": "gc_f1", "rows": [{k: r[k] for k in ("run", "strategy", "sim_time", "evaluations_recomputed")}
                                               for r in rows], "agg": agg, "ref_time": ref_time}}


# ---------------------------------------------------------------------------- GC-05..F5
def _gc_sweep(spec, profile, jobs, param, values, label, strategies=("aucun", "young"), no_stagnation=False,
              is_lg=False):
    runs = profile["gc_sweep_runs"]
    if is_lg:
        rows = []
        for v in values:
            rs, _ = _campaign(profile, [dict(CKPT_REF)], list(strategies), runs, jobs, lg=v, no_stagnation=no_stagnation)
            rows += rs
    else:
        configs = [{**CKPT_REF, param: v} for v in values]
        rows, _ = _campaign(profile, configs, list(strategies), runs, jobs, no_stagnation=no_stagnation)
    write_csv(results_dir(spec.id) / "data.csv", rows)
    agg = _aggregate(rows, [param, "strategy"])
    table = _table(agg, [(param, label), ("strategy", "Stratégie")])
    return agg, table


def _sweep_plot(agg, param, label, strategies):
    return {"kind": "gc_sweep", "agg": agg, "param": param, "label": label, "strategies": list(strategies)}


def gc_f2(spec, profile, jobs):
    values = [0.01, 0.02, 0.05, 0.1, 0.2]
    agg, table = _gc_sweep(spec, profile, jobs, "eta", values, "η (s⁻¹)")
    y = {a["eta"]: a for a in agg if a["strategy"] == "young"}
    return {"headline": "gain en temps (Young) : " + " ; ".join(f"η={v} → {fmt_gain(y[v]['gain_time'])}" for v in (0.01, 0.05, 0.2)),
            "verdict": "OK", "markdown": table, "plot": _sweep_plot(agg, "eta", "η (s⁻¹)", ["aucun", "young"])}


def gc_f3(spec, profile, jobs):
    values = [15000.0, 30000.0, 60000.0, 90000.0]
    agg, table = _gc_sweep(spec, profile, jobs, "lg", values, "lg (MI)", no_stagnation=True, is_lg=True)
    for a in agg:
        a["task_s"] = a["lg"] / TASK["mips"]
    y = {a["lg"]: a for a in agg if a["strategy"] == "young"}
    return {"headline": "gain en temps (Young), tâche GP complète : "
                        + " ; ".join(f"{v / TASK['mips']:.0f} s → {fmt_gain(y[v]['gain_time'])}" for v in values),
            "verdict": "OK",
            "markdown": "Arrêt par stagnation désactivé : GP exécute toutes ses générations, la durée de la tâche vaut lg / mips.\n\n"
                        + table,
            "plot": _sweep_plot(agg, "task_s", "Durée de la tâche GP sans panne (s)", ["aucun", "young"])}


def gc_f4(spec, profile, jobs):
    values = [0.0, 0.5, 0.9, 1.0]
    agg, table = _gc_sweep(spec, profile, jobs, "p_rollback", values, "p")
    y = {a["p_rollback"]: a for a in agg if a["strategy"] == "young"}
    return {"headline": "gain en temps (Young) : " + " ; ".join(f"p={v} → {fmt_gain(y[v]['gain_time'])}" for v in values),
            "verdict": "OK", "markdown": table,
            "plot": _sweep_plot(agg, "p_rollback", "p (restauration réussie)", ["aucun", "young"])}


def gc_f5(spec, profile, jobs):
    values = [0.1, 0.5, 2.0, 5.0]
    agg, table = _gc_sweep(spec, profile, jobs, "phi_c", values, "φc (s)")
    y = {a["phi_c"]: a for a in agg if a["strategy"] == "young"}
    return {"headline": "gain en temps (Young) : " + " ; ".join(f"φc={v} s → {fmt_gain(y[v]['gain_time'])}" for v in values),
            "verdict": "OK", "markdown": table, "plot": _sweep_plot(agg, "phi_c", "φc (s)", ["aucun", "young"])}


# ---------------------------------------------------------------------------- GC-03
def gc_v1(spec, profile, jobs):
    runs = profile["gp_seeds"]
    configs = [{**CKPT_REF, "eta": 0.2, "p_rollback": p} for p in (1.0, 0.5)]
    rows, _ = _campaign(profile, configs, ["génération", "young", "aucun"], runs, jobs)
    for r in rows:
        r["count_ok"] = r["evaluations_total"] == r["evaluations_useful"] + r["evaluations_recomputed"]
    write_csv(results_dir(spec.id) / "data.csv", rows)
    n = len(rows)
    same_law = sum(r["same_law"] for r in rows)
    same_theta = sum(r["same_theta"] for r in rows)
    count_ok = sum(r["count_ok"] for r in rows)
    rollbacks = sum(r["rollbacks"] for r in rows)
    restarts = sum(r["restarts"] for r in rows)
    ok = same_law == n and same_theta == n and count_ok == n and rollbacks > 0 and restarts > 0
    table = md_table(["Contrôle", "Résultat"], [
        ["Exécutions (η = 0,2, p ∈ {1 ; 0,5})", n],
        ["Rollbacks / redémarrages exercés", f"{rollbacks} / {restarts}"],
        ["Loi finale identique à la référence sans panne", f"{same_law}/{n}"],
        ["θ final identique", f"{same_theta}/{n}"],
        ["total = utiles + recalculées", f"{count_ok}/{n}"]])
    return {"headline": f"loi identique {same_law}/{n}, θ identique {same_theta}/{n}, "
                        f"{rollbacks} rollbacks et {restarts} redémarrages exercés",
            "verdict": "RÉUSSI" if ok else "ÉCHOUÉ", "markdown": table,
            "plot": {"kind": "none"}}
