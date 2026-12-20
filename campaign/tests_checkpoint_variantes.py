"""Axe E — compatibilité des variantes avec le checkpointing : exactitude de la reprise (E-01), état sauvegardé
(E-02), gain sous pannes (E-03), ré-optimisation sous pannes (E-04).

Durée d'une génération = évaluations réellement effectuées × 0,0125 s (une génération de GP-M avec DE coûte
plus qu'une génération de GP) ; graines GP 43 + r et graines de pannes 7 + r, communes à toutes les
stratégies d'un même run (comparaisons appariées)."""
import json
import os
import tempfile
import time

from .common import fmt_ci, md_table, mean_ci, paired_gain, fmt_gain, pmap, results_dir, write_csv
from .variants import (FAIL_SEED0, GP_SEED0, ORDER, SHORT, build, ck_params, load_casebase, median, quantile,
                       run_checkpointed)

STRATEGIES = ["aucun", "young", "génération"]
LABEL = {"aucun": "sans checkpoint", "young": "Young", "génération": "une sauvegarde par génération"}


# ---------------------------------------------------------------------------- E-01
def _e01_job(args):
    profile, variant, r, p = args
    cb = load_casebase()
    ref = run_checkpointed(variant, profile, GP_SEED0 + r, ck_params("aucun", FAIL_SEED0 + r, eta=0.0), cb)
    res = run_checkpointed(variant, profile, GP_SEED0 + r, ck_params("young", FAIL_SEED0 + r, eta=0.2, p_rollback=p), cb)
    st = res["stats"]
    return {"variant": variant, "run": r, "p_rollback": p, "failures": st["failures"], "rollbacks": st["rollbacks"],
            "restarts": st["restarts"], "restore_failures": st["restore_failures"],
            "same_law": res["law_text"] == ref["law_text"], "same_theta": res["theta"] == ref["theta"],
            "same_evaluations": res["evaluations"] == ref["evaluations"], "theta": res["theta"]}


def e01(spec, profile, jobs):
    rows = pmap(_e01_job, [(profile, v, r, p) for v in ORDER for r in range(profile["exact_runs"])
                           for p in (1.0, 0.5)], jobs)
    write_csv(results_dir(spec.id) / "data.csv", rows)
    ok = {v: sum(r["same_law"] and r["same_theta"] and r["same_evaluations"] for r in rows if r["variant"] == v)
          for v in ORDER}
    n = {v: sum(1 for r in rows if r["variant"] == v) for v in ORDER}
    all_ok = all(ok[v] == n[v] for v in ORDER)
    trows = [[SHORT[v], f"{ok[v]}/{n[v]}",
              f"{sum(r['failures'] for r in rows if r['variant'] == v) / n[v]:.1f}",
              f"{sum(r['rollbacks'] for r in rows if r['variant'] == v) / n[v]:.1f}",
              f"{sum(r['restarts'] for r in rows if r['variant'] == v) / n[v]:.1f}"] for v in ORDER]
    return {"headline": f"reprise exacte : {sum(ok.values())}/{sum(n.values())} runs (loi, θ et évaluations identiques)",
            "verdict": "OK" if all_ok else "ÉCHEC", "exact": {v: ok[v] / n[v] for v in ORDER},
            "markdown": "Pannes fréquentes (η = 0,2 s⁻¹), intervalle de Young, restaurations fiables (p = 1) puis non "
                        "fiables (p = 0,5). Référence : même graine sans panne. L'état sauvegardé contient la "
                        "population, les coûts, le générateur aléatoire et, pour les variantes, la table Q et le "
                        "journal du bandit (R) et les compteurs de la DE (M).\n\n"
                        + md_table(["Configuration", "Runs identiques", "Pannes / run", "Rollbacks / run",
                                    "Redémarrages / run"], trows), "plot": None}


# ---------------------------------------------------------------------------- E-02
def _e02_job(args):
    profile, variant = args
    eng, _, _ = build(variant, profile, GP_SEED0, casebase=load_casebase())
    eng.initialize()
    out, gen_evals = [], []
    marks = sorted({1, min(10, profile["v_generations"]), profile["v_generations"]})
    while eng.generation < marks[-1] and not eng.done:
        e0 = eng.evaluations
        eng.step()
        gen_evals.append(eng.evaluations - e0)
        if eng.generation in marks or eng.done:
            t0 = time.perf_counter()
            text = json.dumps(eng.snapshot())
            t1 = time.perf_counter()
            fd, path = tempfile.mkstemp(suffix=".json")
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(text)
                f.flush()
                os.fsync(f.fileno())
            t2 = time.perf_counter()
            clone, _, _ = build(variant, profile, GP_SEED0, casebase=load_casebase())
            with open(path, encoding="utf-8") as f:
                clone.restore(json.loads(f.read()))
            t3 = time.perf_counter()
            os.remove(path)
            snap = json.loads(text)
            extra = len(json.dumps(snap.get("hybrid", {}))) if "hybrid" in snap else 0
            out.append({"variant": variant, "generation": eng.generation, "state_kb": len(text) / 1024,
                        "variant_state_kb": extra / 1024, "serialize_ms": 1000 * (t1 - t0),
                        "save_ms": 1000 * (t2 - t1), "restore_ms": 1000 * (t3 - t2),
                        "generation_s": median(gen_evals) * 0.0125})
    return out


def e02(spec, profile, jobs):
    rows = [x for xs in pmap(_e02_job, [(profile, v) for v in ORDER], jobs) for x in xs]
    write_csv(results_dir(spec.id) / "data.csv", rows)
    last = {}
    for r in rows:
        last[r["variant"]] = r
    base = last["standard"]["state_kb"]
    over = {v: 100 * (last[v]["state_kb"] - base) / base for v in ORDER}
    trows = [[SHORT[v], last[v]["generation"], f"{last[v]['state_kb']:.1f}", f"{last[v]['variant_state_kb']:.2f}",
              f"{over[v]:+.1f} %", f"{last[v]['serialize_ms']:.1f}", f"{last[v]['save_ms']:.1f}",
              f"{last[v]['restore_ms']:.1f}", f"{last[v]['generation_s']:.2f}"] for v in ORDER]
    worst = max(ORDER[1:], key=lambda v: last[v]["variant_state_kb"])
    return {"headline": f"état GP {base:.0f} Ko ; ajout des variantes au plus {last[worst]['variant_state_kb']:.1f} Ko "
                        f"({SHORT[worst]}) ; restauration ≤ {max(last[v]['restore_ms'] for v in ORDER):.0f} ms",
            "verdict": "OK" if all(last[v]["variant_state_kb"] <= 0.1 * base for v in ORDER) else "À DISCUTER",
            "markdown": "État sérialisé en JSON comme en SVM, écrit sur disque (fsync) puis relu et restauré dans un "
                        "moteur neuf ; mesures sur cette machine. Écart = taille totale par rapport à GP (la "
                        "population diffère d'une variante à l'autre) ; « part variante » = ce que la variante ajoute "
                        "à l'état.\n\n"
                        + md_table(["Configuration", "Génération", "État (Ko)", "Part variante (Ko)", "Écart vs GP",
                                    "Sérialisation (ms)", "Sauvegarde (ms)", "Restauration (ms)",
                                    "Génération simulée (s)"], trows),
            "plot": {"kind": "bars", "title": "Taille de l'état sauvegardé et temps de restauration",
                     "panels": [{"title": "État (Ko)", "categories": [SHORT[v] for v in ORDER], "ylabel": "Ko",
                                 "series": {"état": {"values": [last[v]["state_kb"] for v in ORDER]}}},
                                {"title": "Restauration (ms)", "categories": [SHORT[v] for v in ORDER],
                                 "ylabel": "ms", "series": {"restauration": {"values": [last[v]["restore_ms"]
                                                                                       for v in ORDER]}}}]}}


# ---------------------------------------------------------------------------- E-03
def _e03_job(args):
    profile, variant, r, strategy = args
    res = run_checkpointed(variant, profile, GP_SEED0 + r, ck_params(strategy, FAIL_SEED0 + r), load_casebase())
    st = res["stats"]
    return {"variant": variant, "run": r, "strategy": strategy, "sim_time": st["sim_time"],
            "useful_time": st["useful_time"], "lost_time": st["lost_time"], "checkpoints": st["checkpoints"],
            "failures": st["failures"], "evaluations_recomputed": res["evaluations_recomputed"],
            "evaluations": res["evaluations"], "law": res["law_text"]}


def e03(spec, profile, jobs):
    runs = profile["ck_runs"]
    rows = pmap(_e03_job, [(profile, v, r, s) for v in ORDER for r in range(runs) for s in STRATEGIES], jobs)
    write_csv(results_dir(spec.id) / "data.csv", rows)
    trows, gains, plot = [], {}, {}
    for v in ORDER:
        by = {s: sorted((r for r in rows if r["variant"] == v and r["strategy"] == s), key=lambda r: r["run"])
              for s in STRATEGIES}
        same = sum(len({by[s][i]["law"] for s in STRATEGIES}) == 1 for i in range(runs))
        g_t = paired_gain([r["sim_time"] for r in by["aucun"]], [r["sim_time"] for r in by["young"]])
        g_e = paired_gain([r["evaluations_recomputed"] for r in by["aucun"]],
                          [r["evaluations_recomputed"] for r in by["young"]])
        gains[v] = g_t
        for s in STRATEGIES:
            t = [r["sim_time"] for r in by[s]]
            trows.append([SHORT[v], LABEL[s], fmt_ci(mean_ci(t)), f"{quantile(t, 0.99):.1f}",
                          fmt_ci(mean_ci([r["evaluations_recomputed"] for r in by[s]]), 0),
                          "—" if s == "aucun" else fmt_gain(paired_gain([r["sim_time"] for r in by["aucun"]], t)),
                          f"{same}/{runs}" if s == "aucun" else ""])
        plot[SHORT[v]] = {"values": [mean_ci([r["sim_time"] for r in by[s]])["mean"] for s in STRATEGIES],
                          "err": [mean_ci([r["sim_time"] for r in by[s]])["ci95"] for s in STRATEGIES]}
    pos = [v for v in ORDER if gains[v]["gain_pct"] is not None and gains[v]["gain_pct"] - gains[v]["ci95_pct"] > 0]
    return {"headline": f"gain de temps CVM (Young) : GP {fmt_gain(gains['standard'])} ; significatif pour "
                        f"{len(pos)}/{len(ORDER)} configurations", "verdict": "OK" if len(pos) == len(ORDER) else "À DISCUTER",
            "gains": {v: gains[v] for v in ORDER},
            "markdown": f"η = 0,05 s⁻¹, φc = 0,5 s, p = 0,9, ε = 0,5 s, δ = 2 s ; {runs} runs appariés par "
                        f"configuration. Gain = réduction appariée du temps CVM par rapport à « sans checkpoint ». "
                        f"Loi identique = même loi pour les trois stratégies.\n\n"
                        + md_table(["Configuration", "Stratégie", "Temps CVM (s)", "99ᵉ centile (s)",
                                    "Éval. recalculées", "Gain", "Loi identique"], trows),
            "plot": {"kind": "bars", "title": "Temps CVM moyen sous pannes (η = 0,05) par stratégie",
                     "panels": [{"title": "", "categories": [LABEL[s] for s in STRATEGIES], "ylabel": "temps CVM (s)",
                                 "series": plot}]}}


# ---------------------------------------------------------------------------- E-04
def _e04_job(args):
    profile, r = args
    from .tests_reopt import cycle, history_base, old_run
    old = old_run(profile, r)
    cb = history_base(old)
    out = []
    for v in ORDER:
        for s in ("aucun", "young"):
            x = cycle(profile, r, v, old, cb, ck=ck_params(s, FAIL_SEED0 + r))
            x["strategy"] = s
            x.pop("new_law")
            out.append(x)
    return out


def e04(spec, profile, jobs):
    runs = profile["reopt_runs"]
    rows = [x for xs in pmap(_e04_job, [(profile, r) for r in range(runs)], jobs) for x in xs]
    write_csv(results_dir(spec.id) / "data.csv", rows)
    t = lambda v, s: [r["optimization_s"] for r in sorted(rows, key=lambda r: r["run"])
                      if r["variant"] == v and r["strategy"] == s]
    trows, med = [], {}
    for v in ORDER:
        g = paired_gain(t(v, "aucun"), t(v, "young"))
        med[v] = median(t(v, "young"))
        trows.append([SHORT[v], fmt_ci(mean_ci(t(v, "aucun"))), fmt_ci(mean_ci(t(v, "young"))), fmt_gain(g),
                      f"{quantile(t(v, 'aucun'), 0.99):.1f} / {quantile(t(v, 'young'), 0.99):.1f}"])
    faster = [SHORT[v] for v in ORDER[1:] if med[v] < med["standard"]]
    return {"headline": f"ré-optimisation sous pannes avec checkpoint : GP {med['standard']:.1f} s (médiane) ; plus "
                        f"rapides : {', '.join(faster) or 'aucune variante'}", "verdict": "OK",
            "markdown": f"Cycle de D-04 (k : 2 → 4) exécuté sur une CVM en panne (η = 0,05 s⁻¹), sans checkpoint et "
                        f"avec l'intervalle de Young ; {runs} runs appariés. Temps = durée de la ré-optimisation "
                        f"(temps CVM simulé, sauvegardes et reprises comprises).\n\n"
                        + md_table(["Configuration", "Sans checkpoint (s)", "Young (s)", "Gain", "99ᵉ centile (s)"],
                                   trows),
            "plot": {"kind": "boxes", "title": "Durée de ré-optimisation sous pannes (Young)",
                     "groups": [SHORT[v] for v in ORDER], "metrics": ["aucun", "young"],
                     "labels": {"aucun": "Sans checkpoint (s)", "young": "Avec checkpoint, Young (s)"},
                     "data": {s: {SHORT[v]: t(v, s) for v in ORDER} for s in ("aucun", "young")}}}
