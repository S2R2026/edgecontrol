"""Domaine AR : tests de l'article rejoués avec leur protocole d'origine (Tables 3 à 11).

Ces tests reprennent exactement les conditions des premiers tests de l'article (version précédente
du simulateur) pour vérifier que la version actuelle reproduit les valeurs publiées :
  - lois de commande : graine 43, perturbation de −0,5 à 6 s sur 12 s, bruit 0,1 sur 5 tirages
    (moyenne ± écart-type de population, comme dans la Table 6) ;
  - checkpointing : Monte-Carlo de 200 runs, graine des pannes 7 + r (réglage du calculateur),
    intervalle choisi par le modèle (K*) ou par Young, aucune sauvegarde finale.

Chaque test compare valeur par valeur au tableau de l'article : écart absolu et relatif ; statut REPRODUIT
(à la précision publiée), PROCHE (< 1 %) ou ÉCART. Comme dans l'article, gains et ΔH sont calculés à
partir des temps arrondis à 0,01 s.
Les valeurs de l'article sont recopiées dans ARTICLE ci-dessous.
"""
import math
import statistics
from dataclasses import replace

from app.modules.checkpoint import model
from app.modules.checkpoint.executor import CheckpointedExecutor
from app.modules.checkpoint.montecarlo import CounterTask

from .common import (ARTICLE_LAWS, CKPT_REF, TASK, ck_params, gp_config, law_from, md_table, pmap,
                     results_dir, run_gp, run_pid_de, scenario_metrics_for, theta, write_csv, write_json)

AR_MC_RUNS = 200            # protocole de l'article : 200 runs Monte-Carlo
AR_GP_SEED = 43             # graine de la Table 3
AR_NOISE, AR_NOISE_RUNS = 0.1, 5
AR_DIST = {"t": 6.0, "amplitude": -0.5}
WORK = TASK["lg"] / TASK["mips"]
LAW_NAMES = {"PID article": "Baseline PID", "PID-DE article": "PID-DE", "GP article (21)": "GP (21)"}

# ---------------------------------------------------------------------------- valeurs publiées
ARTICLE = {
    "T3": {"GP θ": 0.0876255, "PID-DE θ": 0.0778892},
    "T4": {"Baseline PID": {"iae": 0.77867, "ise": 0.36127, "overshoot": 9.431, "rise_time": 0.55, "settling": 6.00,
                            "steady_error": 0.00608, "energy": 43.09},
           "PID-DE": {"iae": 0.66829, "ise": 0.34139, "overshoot": 0.355, "rise_time": 0.65, "settling": 5.30,
                      "steady_error": 0.00488, "energy": 43.75},
           "GP (21)": {"iae": 1.17379, "ise": 0.51958, "overshoot": 16.296, "rise_time": 0.90, "settling": None,
                       "steady_error": 0.04689, "energy": 35.67}},
    "T5": {"Baseline PID": {"recovery_time": 2.15, "peak_deviation": 0.520, "iae_after": 0.301},
           "PID-DE": {"recovery_time": 1.15, "peak_deviation": 0.516, "iae_after": 0.215},
           "GP (21)": {"recovery_time": 4.15, "peak_deviation": 0.548, "iae_after": 0.630}},
    "T6": {"Baseline PID": {"ise": (0.359, 0.0261), "chatter": (193, 9.37), "energy": (579, 48)},
           "PID-DE": {"ise": (0.335, 0.0295), "chatter": (262, 12.8), "energy": (1050, 89.2)},
           "GP (21)": {"ise": (0.526, 0.00856), "chatter": (7.88, 0.431), "energy": (37.1, 0.649)}},
    "T7": {"aucun": 77.08, "young": 42.63, "K*": 42.63},
    "T8": {0.0: {"K": 1, "I": 30.00, "H": 30.50, "MC avec": 30.00, "MC sans": 30.00},
           0.01: {"K": 3, "I": 10.00, "H": 33.43, "MC avec": 33.77, "MC sans": 35.70},
           0.05: {"K": 7, "I": 4.29, "H": 39.08, "MC avec": 42.63, "MC sans": 77.08}},
    "T9": {0.1: {"K": 16, "I": 1.88, "MC K*": 37.74, "MC Young": 37.74, "Gain K* (%)": 51.04},
           0.5: {"K": 7, "I": 4.29, "MC K*": 42.63, "MC Young": 42.63, "Gain K* (%)": 44.69},
           1.0: {"K": 5, "I": 6.00, "MC K*": 46.19, "MC Young": 46.06, "Gain K* (%)": 40.08},
           5.0: {"K": 3, "I": 10.00, "MC K*": 67.46, "MC Young": 68.67, "Gain K* (%)": 12.48},
           10.0: {"K": 2, "I": 15.00, "MC K*": 86.49, "MC Young": 77.08, "Gain K* (%)": -12.21}},
    "T10": {0.0: {"H": 41.63, "MC avec": 93.03, "MC sans": 77.08, "Travail perdu": 47.47, "Gain (%)": -20.69},
            0.5: {"H": 40.21, "MC avec": 61.77, "MC sans": 77.08, "Travail perdu": 22.74, "Gain (%)": 19.86},
            0.9: {"H": 39.08, "MC avec": 42.63, "MC sans": 77.08, "Travail perdu": 7.50, "Gain (%)": 44.69},
            1.0: {"H": 38.79, "MC avec": 38.84, "MC sans": 77.08, "Travail perdu": 4.44, "Gain (%)": 49.61}},
    "T11": {"η = 0, φc = 10": {"cfg": {"eta": 0.0, "phi_c": 10.0}, "H": 40.00, "MC": 30.00, "ΔH": -10.00},
            "η = 0,01, φc = 10": {"cfg": {"eta": 0.01, "phi_c": 10.0}, "H": 49.50, "MC": 35.70, "ΔH": -13.80},
            "η = 0,05, p = 0,9": {"cfg": {"eta": 0.05, "p_rollback": 0.9}, "H": 39.08, "MC": 42.63, "ΔH": 3.55},
            "η = 0,05, p = 0": {"cfg": {"eta": 0.05, "p_rollback": 0.0}, "H": 41.63, "MC": 93.03, "ΔH": 51.40}},
}


# ---------------------------------------------------------------------------- comparaison
def _decimals(v):
    """Nombre de décimales de la valeur publiée (la précision de comparaison)."""
    s = repr(float(v))
    if "e" in s:
        return 6
    return max(0, len(s.split(".")[1].rstrip("0"))) if "." in s else 0


def _cmp(label, quantity, published, obtained, decimals=None):
    """Ligne de comparaison : écart et statut REPRODUIT / ÉCART à la précision publiée."""
    if published is None or obtained is None or (isinstance(obtained, float) and not math.isfinite(obtained)):
        same = published is None and (obtained is None or not math.isfinite(obtained))
        return {"élément": label, "grandeur": quantity, "article": published, "campagne": obtained,
                "écart": None, "écart (%)": None, "statut": "REPRODUIT" if same else "ÉCART"}
    d = _decimals(published) if decimals is None else decimals
    tol = 0.5 * 10 ** (-d) + 1e-9
    diff = obtained - published
    rel = abs(diff / published) if published else (0.0 if abs(diff) <= tol else float("inf"))
    status = "REPRODUIT" if abs(diff) <= tol else ("PROCHE (< 1 %)" if rel < 0.01 else "ÉCART")
    return {"élément": label, "grandeur": quantity, "article": published, "campagne": round(obtained, max(d, 2) + 2),
            "écart": round(diff, max(d, 2) + 2),
            "écart (%)": round(100 * diff / published, 2) if published else None, "statut": status}


def _finish(spec, rows, headline_extra="", plot=None, extra=None):
    write_csv(results_dir(spec.id) / "data.csv", rows)
    ok = sum(r["statut"] == "REPRODUIT" for r in rows)
    near = sum(r["statut"] == "PROCHE (< 1 %)" for r in rows)
    verdict = "REPRODUIT" if ok == len(rows) else ("REPRODUIT (≤ 1 %)" if ok + near == len(rows) else "ÉCART")
    table = md_table(["Élément", "Grandeur", "Article", "Campagne", "Écart", "Écart (%)", "Statut"],
                     [[r["élément"], r["grandeur"], _f(r["article"]), _f(r["campagne"]), _f(r["écart"]),
                       _f(r["écart (%)"]), r["statut"]] for r in rows])
    out = {"headline": f"{ok}/{len(rows)} valeurs de l'article reproduites à la précision publiée, "
                       f"{near} à moins de 1 %, {len(rows) - ok - near} en écart{headline_extra}",
           "verdict": verdict, "comparison": rows, "markdown": table, "plot": plot}
    out.update(extra or {})
    return out


def _f(v):
    if v is None:
        return "—"
    if isinstance(v, float):
        return f"{v:.6g}"
    return str(v)


# ---------------------------------------------------------------------------- AR-01 : génération de la loi
def ar_t3(spec, profile, jobs):
    gp = run_gp(gp_config({"gp_pop": 40, "gp_generations": 50}, AR_GP_SEED))
    de = run_pid_de({"de_pop": profile["de_pop"], "de_iterations": profile["de_iterations"]}, AR_GP_SEED)
    rows = [_cmp("GP (graine 43, population 40, 50 générations)", "θ", ARTICLE["T3"]["GP θ"], gp["theta"]),
            _cmp("PID-DE", "θ", ARTICLE["T3"]["PID-DE θ"], de["theta"]),
            _cmp("Loi GP (21) de l'article, rejouée", "θ", ARTICLE["T3"]["GP θ"], theta(ARTICLE_LAWS["GP article (21)"]))]
    write_json(results_dir(spec.id) / "laws.json", {"GP": gp, "PID-DE": de})
    out = _finish(spec, rows, extra={"gp_law": gp["law_text"], "gp_generations": gp["generations"],
                                     "gp_stop_reason": gp["stop_reason"], "de_law": de["law_text"]})
    out["markdown"] += (f"\n\nLoi GP obtenue (graine 43) : `{gp['law_text']}` — {gp['generations']} générations, "
                        f"{gp['stop_reason']}.\n\nLoi PID-DE obtenue : `{de['law_text']}`.\n\n"
                        "La loi GP dépend de la version du simulateur et de la plateforme (bibliothèque "
                        "mathématique) : une graine identique ne redonne pas la loi (21). La loi (21) elle-même "
                        "est rejouée exactement (troisième ligne).")
    return out


# ---------------------------------------------------------------------------- AR-02 : performance nominale
T4_KEYS = [("iae", "IAE"), ("ise", "ISE"), ("overshoot", "Dépassement (%)"), ("rise_time", "Montée (s)"),
           ("settling", "Réponse (s)"), ("steady_error", "Erreur finale"), ("energy", "Eσ")]


def _law_items(with_gp43=True):
    items = [(LAW_NAMES[k], v) for k, v in ARTICLE_LAWS.items()]
    if with_gp43:
        p = results_dir("AR-01") / "laws.json"
        if p.exists():
            from .common import read_json
            items.append(("GP (graine 43, cette version)", law_from(read_json(p)["GP"]["law"])))
    return items


def ar_t4(spec, profile, jobs):
    rows, curves = [], {}
    for name, tree in _law_items():
        m, out = scenario_metrics_for(tree, {"duration": 10.0})
        curves[name] = {"t": [k * 0.05 for k in range(len(out["sigma"]))], "sigma": out["sigma"],
                        "alpha": [a[0] if isinstance(a, (list, tuple)) else a for a in out["alpha"]]}
        ref = ARTICLE["T4"].get(name)
        if ref is None:
            continue
        for k, lab in T4_KEYS:
            got = m.get(k)
            if k == "settling" and (got is None or got >= 10.0 - 1e-9):
                got = None  # « Not reached » dans l'article
            rows.append(_cmp(name, lab, ref[k], got))
    return _finish(spec, rows, plot={"kind": "ar_signals", "curves": curves, "signal": "sigma",
                                     "ylabel": "Commande σ(t)", "name": "effort_nominal"})


# ---------------------------------------------------------------------------- AR-03 : perturbation
def ar_t5(spec, profile, jobs):
    rows, curves = [], {}
    for name, tree in _law_items():
        m, out = scenario_metrics_for(tree, {"duration": 12.0, "disturbances": [AR_DIST]})
        curves[name] = {"t": [k * 0.05 for k in range(len(out["alpha"]))],
                        "alpha": [a[0] if isinstance(a, (list, tuple)) else a for a in out["alpha"]]}
        ref = ARTICLE["T5"].get(name)
        if ref is None:
            continue
        for k, lab in (("recovery_time", "Récupération (s)"), ("peak_deviation", "Écart maximal"),
                       ("iae_after", "IAE après")):
            rows.append(_cmp(name, lab, ref[k], m.get(k)))
    return _finish(spec, rows, plot={"kind": "ar_signals", "curves": curves, "signal": "alpha",
                                     "ylabel": "Sortie α0(t)", "name": "perturbation", "vline": AR_DIST["t"]})


# ---------------------------------------------------------------------------- AR-04 : bruit de mesure
def ar_t6(spec, profile, jobs):
    rows, raw = [], []
    for name, tree in _law_items():
        vals = [scenario_metrics_for(tree, {"duration": 10.0, "noise": AR_NOISE}, seed=s)[0]
                for s in range(AR_NOISE_RUNS)]
        for k in ("ise", "chatter", "energy"):
            xs = [v[k] for v in vals]
            raw += [{"loi": name, "grandeur": k, "tirage": i, "valeur": x} for i, x in enumerate(xs)]
            ref = ARTICLE["T6"].get(name)
            if ref is None:
                continue
            lab = {"ise": "ISE", "chatter": "Chatter", "energy": "Eσ"}[k]
            mean_pub, sd_pub = ref[k]
            dm = 3 - int(math.floor(math.log10(abs(mean_pub)))) - 1   # 3 chiffres significatifs publiés
            ds = 3 - int(math.floor(math.log10(abs(sd_pub)))) - 1
            rows.append(_cmp(name, f"{lab} moyenne", mean_pub, statistics.mean(xs), dm))
            rows.append(_cmp(name, f"{lab} écart-type", sd_pub, statistics.pstdev(xs), ds))
    write_csv(results_dir(spec.id) / "runs.csv", raw)
    return _finish(spec, rows)


# ---------------------------------------------------------------------------- Monte-Carlo du protocole
def _mc(cfg, strategy, units=TASK["units"]):
    """Moyennes sur 200 runs (graine 7 + r) pour une stratégie 'aucun', 'young' ou 'K*'."""
    c = {**CKPT_REF, **cfg}
    p = ck_params(**c, unit_time=WORK / units)
    if strategy == "aucun":
        p = replace(p, enabled=False)
    elif strategy == "young":
        p = replace(p, interval=0.0) if c["eta"] > 0 else replace(p, enabled=False)
    else:
        k, _ = model.optimal_k(WORK, c["eta"], c["phi_c"], c["p_rollback"], c["rollback_cost"], c["restart_cost"])
        p = replace(p, interval=WORK / k)
    sums = {"sim_time": 0.0, "lost_time": 0.0}
    for r in range(AR_MC_RUNS):
        st = CheckpointedExecutor(replace(p, seed=p.seed + r)).run(CounterTask(units))
        for k in sums:
            sums[k] += st[k]
    return {k: v / AR_MC_RUNS for k, v in sums.items()}


def _mc_job(args):
    return _mc(*args)


def _r2(x):
    """Arrondi à 0,01 s : l'article calcule gains et écarts à partir des temps publiés (arrondis)."""
    return round(x, 2)


def _gain(none, with_ck):
    return 100 * (_r2(none) - _r2(with_ck)) / _r2(none)


def _model(cfg):
    c = {**CKPT_REF, **cfg}
    k, h = model.optimal_k(WORK, c["eta"], c["phi_c"], c["p_rollback"], c["rollback_cost"], c["restart_cost"])
    return k, WORK / k, h


def ar_t7(spec, profile, jobs):
    res = dict(zip(("aucun", "young", "K*"), pmap(_mc_job, [({}, s) for s in ("aucun", "young", "K*")], jobs)))
    base = res["aucun"]["sim_time"]
    names = {"aucun": "Sans checkpoint", "young": "Young", "K*": "Intervalle du modèle"}
    rows = [_cmp(names[s], "Temps moyen (s)", ARTICLE["T7"][s], res[s]["sim_time"]) for s in res]
    rows += [_cmp(names[s], "Gain (%)", 44.69, _gain(base, res[s]["sim_time"]))
             for s in ("young", "K*")]
    return _finish(spec, rows, plot={"kind": "ar_bars", "labels": [names[s] for s in res],
                                     "article": [ARTICLE["T7"][s] for s in res],
                                     "campagne": [res[s]["sim_time"] for s in res], "ylabel": "Temps moyen (s)",
                                     "name": "avec_sans_checkpoint"})


def ar_t8(spec, profile, jobs):
    etas = list(ARTICLE["T8"])
    mc = pmap(_mc_job, [({"eta": e}, s) for e in etas for s in ("K*", "aucun")], jobs)
    rows, plot = [], {"x": etas, "H": [], "avec": [], "sans": []}
    for i, e in enumerate(etas):
        k, iv, h = _model({"eta": e})
        a, s = mc[2 * i]["sim_time"], mc[2 * i + 1]["sim_time"]
        ref = ARTICLE["T8"][e]
        lab = f"η = {e}"
        rows += [_cmp(lab, "K*", ref["K"], k), _cmp(lab, "Iopt (s)", ref["I"], iv), _cmp(lab, "H(K*) (s)", ref["H"], h),
                 _cmp(lab, "MC avec (s)", ref["MC avec"], a), _cmp(lab, "MC sans (s)", ref["MC sans"], s)]
        plot["H"].append(h), plot["avec"].append(a), plot["sans"].append(s)
    return _finish(spec, rows, plot={"kind": "ar_lines", "x": etas, "xlabel": "Taux de panne η (s⁻¹)",
                                     "series": {"H(K*)": plot["H"], "MC avec checkpoint": plot["avec"],
                                                "MC sans checkpoint": plot["sans"]},
                                     "ylabel": "Temps (s)", "name": "taux_de_panne"})


def ar_t9(spec, profile, jobs):
    phis = list(ARTICLE["T9"])
    mc = pmap(_mc_job, [({"phi_c": f}, s) for f in phis for s in ("K*", "young", "aucun")], jobs)
    rows, series = [], {"MC K*": [], "MC Young": []}
    for i, f in enumerate(phis):
        k, iv, _ = _model({"phi_c": f})
        opt, yg, none = (mc[3 * i + j]["sim_time"] for j in range(3))
        ref = ARTICLE["T9"][f]
        lab = f"φc = {f} s"
        rows += [_cmp(lab, "K*", ref["K"], k), _cmp(lab, "Iopt (s)", ref["I"], iv),
                 _cmp(lab, "MC K* (s)", ref["MC K*"], opt), _cmp(lab, "MC Young (s)", ref["MC Young"], yg),
                 _cmp(lab, "Gain K* (%)", ref["Gain K* (%)"], _gain(none, opt))]
        series["MC K*"].append(opt), series["MC Young"].append(yg)
    return _finish(spec, rows, plot={"kind": "ar_lines", "x": phis, "xlabel": "Coût de sauvegarde φc (s)",
                                     "series": series, "ylabel": "Temps (s)", "name": "cout_sauvegarde",
                                     "hline": 77.08})


def ar_t10(spec, profile, jobs):
    ps = list(ARTICLE["T10"])
    mc = pmap(_mc_job, [({"p_rollback": p}, s) for p in ps for s in ("K*", "aucun")], jobs)
    rows, series = [], {"H(K*)": [], "MC avec checkpoint": []}
    for i, p in enumerate(ps):
        _, _, h = _model({"p_rollback": p})
        a, s = mc[2 * i], mc[2 * i + 1]
        ref = ARTICLE["T10"][p]
        lab = f"p = {p}"
        rows += [_cmp(lab, "H(K*) (s)", ref["H"], h), _cmp(lab, "MC avec (s)", ref["MC avec"], a["sim_time"]),
                 _cmp(lab, "MC sans (s)", ref["MC sans"], s["sim_time"]),
                 _cmp(lab, "Travail perdu (s)", ref["Travail perdu"], a["lost_time"]),
                 _cmp(lab, "Gain (%)", ref["Gain (%)"], _gain(s["sim_time"], a["sim_time"]))]
        series["H(K*)"].append(h), series["MC avec checkpoint"].append(a["sim_time"])
    return _finish(spec, rows, plot={"kind": "ar_lines", "x": ps, "xlabel": "Probabilité de restauration p",
                                     "series": series, "ylabel": "Temps (s)", "name": "fiabilite_restauration"})


def ar_t11(spec, profile, jobs):
    cases = ARTICLE["T11"]
    mc = pmap(_mc_job, [(v["cfg"], "K*") for v in cases.values()], jobs)
    rows, h_list, mc_list = [], [], []
    for (lab, ref), m in zip(cases.items(), mc):
        _, _, h = _model(ref["cfg"])
        rows += [_cmp(lab, "H(K*) (s)", ref["H"], h), _cmp(lab, "MC (s)", ref["MC"], m["sim_time"]),
                 _cmp(lab, "ΔH (s)", ref["ΔH"], _r2(m["sim_time"]) - _r2(h))]
        h_list.append(h), mc_list.append(m["sim_time"])
    return _finish(spec, rows, plot={"kind": "ar_bars", "labels": list(cases), "article": h_list,
                                     "campagne": mc_list, "ylabel": "Temps (s)", "name": "modele_contre_mc",
                                     "legend": ("H(K*)", "Monte-Carlo")})
