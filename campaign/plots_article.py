"""Graphiques de la campagne : un ou plusieurs PNG par test dans campaign/plots/<ID>/.

Chaque graphique est construit à partir de results/<ID>/summary.json (clé « plot ») : il peut donc
être régénéré sans relancer le test (run_all.py --plots-only). matplotlib est facultatif.
"""

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    HAVE_MPL = True
except ImportError:  # pragma: no cover
    HAVE_MPL = False

from .common import ARTICLE_LAWS, METHODS, law_from, plots_dir, scenario_metrics_for

COLORS = {"GP": "#2563eb", "PID-DE": "#dc2626", "PID article": "#6b7280", "PID-DE article": "#f59e0b",
          "GP article (21)": "#059669", "aucun": "#6b7280", "young": "#2563eb", "K*": "#059669",
          "génération": "#7c3aed", "5.0": "#f59e0b", "secours à chaud": "#dc2626", "réplication active": "#f59e0b"}
LABELS = {"aucun": "sans checkpoint", "young": "Young", "K*": "φ/K*", "génération": "une sauvegarde par génération",
          "theta": "θ", "iae": "IAE", "ise": "ISE", "overshoot": "Dépassement (%)", "settling": "Temps de réponse (s)",
          "steady_error": "Erreur finale |e|", "energy": "Énergie ∫σ²dt", "peak_sigma": "|σ| max",
          "chatter": "Chatter Σ|Δσ|/s", "recovery_time": "Temps de récupération (s)",
          "peak_deviation": "Écart maximal", "iae_after": "IAE après l'événement",
          "failure_drift": "Dérive pendant la panne", "chatter_noise": "Chatter sous bruit 0,1",
          "energy_noise": "Énergie sous bruit 0,1"}
PALETTE = ["#2563eb", "#dc2626", "#059669", "#f59e0b", "#7c3aed", "#0891b2", "#6b7280"]


def _c(name, i=0):
    return COLORS.get(name, PALETTE[i % len(PALETTE)])


def _l(name):
    return LABELS.get(name, name)


def _save(fig, test_id, name):
    out = plots_dir(test_id)
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{name}.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)
    return path.name


def _m(s):
    v = None if s is None else s.get("mean")
    return float("nan") if v is None else v


def _ci(s):
    return 0.0 if s is None or s.get("ci95") is None else s["ci95"]


def _nan(v):
    return float("nan") if v is None else v


# ---------------------------------------------------------------------------- GP
def gp_n1(test_id, p):
    rows = p["rows"]
    metrics = ["theta", "iae", "overshoot", "steady_error", "energy", "chatter"]
    fig, axes = plt.subplots(2, 3, figsize=(13, 7))
    for ax, m in zip(axes.flat, metrics):
        data = [[r[m] for r in rows if r["group"] == g and r[m] is not None] for g in METHODS]
        bp = ax.boxplot(data, patch_artist=True, widths=0.5)
        ax.set_xticks(range(1, len(METHODS) + 1), METHODS)
        for patch, g in zip(bp["boxes"], METHODS):
            patch.set_facecolor(_c(g))
            patch.set_alpha(0.35)
        for i, name in enumerate(ARTICLE_LAWS):
            vals = [r[m] for r in rows if r["group"] == name]
            if vals and vals[0] is not None:
                ax.axhline(vals[0], color=_c(name), ls="--", lw=1.2, label=name)
        ax.set_title(_l(m))
        ax.grid(alpha=0.3)
    axes.flat[0].legend(fontsize=8, loc="upper right")
    fig.suptitle("Performance nominale : une loi par graine (boîtes) et lois publiées (tirets)")
    files = [_save(fig, test_id, "indicateurs_nominaux")]

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 4.5))
    laws = {f"{m} (médiane)": p["median_laws"][m] for m in METHODS}
    laws.update({k: v.to_dict() for k, v in ARTICLE_LAWS.items()})
    for i, (name, law) in enumerate(laws.items()):
        _, out = scenario_metrics_for(law_from(law), {"duration": 10.0})
        t = [k * 0.05 for k in range(len(out["alpha"]))]
        col = _c(name.split(" (")[0], i)
        ls = "-" if "médiane" in name else "--"
        a1.plot(t, [a[0] for a in out["alpha"]], color=col, ls=ls, label=name)
        a2.plot(t, out["sigma"], color=col, ls=ls, label=name)
    a1.axhline(1.0, color="k", lw=0.8, ls=":")
    a1.set(title="Sortie α (position)", xlabel="t (s)")
    a2.set(title="Commande σ", xlabel="t (s)")
    for a in (a1, a2):
        a.grid(alpha=0.3)
    a1.legend(fontsize=8)
    files.append(_save(fig, test_id, "reponses_indicielles"))
    return files


def gp_n2(test_id, p):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for h in p["histories"]:
        ax.plot(range(len(h)), h, color="#93c5fd", lw=0.6, alpha=0.6)
    m = [c["mean"] for c in p["curve"]]
    ci = [c["ci95"] for c in p["curve"]]
    g = range(len(m))
    ax.plot(g, m, color=_c("GP"), lw=2, label="moyenne")
    ax.fill_between(g, [a - b for a, b in zip(m, ci)], [a + b for a, b in zip(m, ci)], color=_c("GP"), alpha=0.2,
                    label="IC à 95 %")
    ax.set(xlabel="Génération", ylabel="Meilleur θ", title="Convergence de GP (une courbe fine par graine)")
    ax.grid(alpha=0.3)
    ax.legend()
    return [_save(fig, test_id, "convergence")]


def by_level(test_id, p):
    metrics = p["metrics"]
    fig, axes = plt.subplots(1, len(metrics), figsize=(4.2 * len(metrics), 4))
    for ax, m in zip(axes, metrics):
        for i, g in enumerate(p["groups"]):
            s = [p["stats"].get(f"{g} | {lv}", {}).get(m) for lv in p["levels"]]
            ys = [_m(x) for x in s]
            if all(y != y for y in ys):
                continue
            ax.errorbar(p["levels"], ys, yerr=[_ci(x) for x in s], marker="o", capsize=3, color=_c(g, i),
                        ls="-" if g in METHODS else "--", label=g)
        ax.set(title=_l(m), xlabel=p["xlabel"])
        ax.grid(alpha=0.3)
    axes[0].legend(fontsize=8)
    return [_save(fig, test_id, "indicateurs")]


def bars(test_id, p):
    metrics = p["metrics"]
    fig, axes = plt.subplots(1, len(metrics), figsize=(4.2 * len(metrics), 4))
    for ax, m in zip(axes, metrics):
        s = [p["stats"][g][m] for g in p["groups"]]
        ax.bar(range(len(s)), [_m(x) for x in s], yerr=[_ci(x) for x in s], capsize=4,
               color=[PALETTE[i] for i in range(len(s))], alpha=0.8)
        ax.set_xticks(range(len(s)), p["groups"], rotation=25, ha="right", fontsize=8)
        ax.set_title(_l(m))
        ax.grid(alpha=0.3, axis="y")
    return [_save(fig, test_id, "variantes")]


def gp_f1(test_id, p):
    files = []
    metrics = ["failure_drift", "recovery_time", "iae_after"]
    for mode, mode_label in (("hold", "dernière commande maintenue"), ("zero", "σ = 0")):
        fig, axes = plt.subplots(len(p["phases"]), len(metrics), figsize=(14, 4 * len(p["phases"])), squeeze=False)
        for r, phase in enumerate(p["phases"]):
            for c, m in enumerate(metrics):
                ax = axes[r][c]
                for i, g in enumerate(p["groups"]):
                    s = [p["stats"][f"{g} | {phase} | {mode} | {d}"][m] for d in p["durations"]]
                    ax.errorbar(p["durations"], [_m(x) for x in s], yerr=[_ci(x) for x in s], marker="o", ms=4,
                                capsize=3, color=_c(g, i), ls="-" if g in METHODS else "--", label=g)
                ax.set(title=f"{_l(m)} — panne en {phase}", xlabel="Durée de la panne (s)")
                ax.grid(alpha=0.3)
        axes[0][0].legend(fontsize=8)
        fig.suptitle(f"Panne de CVM pendant l'exploitation ({mode_label})")
        files.append(_save(fig, test_id, f"indicateurs_panne_{mode}"))

    fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
    t0 = 10.0
    for ax, mode in zip(axes, ("hold", "zero")):
        for i, (name, law) in enumerate(p["example_laws"].items()):
            _, out = scenario_metrics_for(law_from(law), {"duration": 25.0, "fail_mode": mode,
                                                          "failures": [{"t": t0, "duration": 5.0}]})
            t = [k * 0.05 for k in range(len(out["alpha"]))]
            ax.plot(t, [a[0] for a in out["alpha"]], color=_c(name, i), label=name)
        ax.axvspan(t0, t0 + 5.0, color="#fecaca", alpha=0.5, label="CVM en panne")
        ax.axhline(1.0, color="k", lw=0.8, ls=":")
        ax.set(title=f"Panne de 5 s à t = {t0:.0f} s ({'dernière commande maintenue' if mode == 'hold' else 'σ = 0'})",
               xlabel="t (s)", ylabel="α")
        ax.grid(alpha=0.3)
    axes[0].legend(fontsize=8)
    files.append(_save(fig, test_id, "trajectoires_panne"))
    return files


# ---------------------------------------------------------------------------- CK
def ck_n1(test_id, p):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for i, pc in enumerate(sorted({r["phi_c"] for r in p["rows"]})):
        rs = [r for r in p["rows"] if r["phi_c"] == pc]
        ax.plot([r["interval"] for r in rs], [r["overhead_pct"] for r in rs], marker="o", color=PALETTE[i],
                label=f"φc = {pc} s")
    ax.set(xlabel="Intervalle de checkpoint I (s)", ylabel="Surcoût sans panne (%)",
           title="Coût des sauvegardes quand aucune panne ne survient (η = 0)")
    ax.set_yscale("log")
    ax.grid(alpha=0.3, which="both")
    ax.legend()
    return [_save(fig, test_id, "surcout_sans_panne")]


def ck_f1(test_id, p):
    fig, ax = plt.subplots(figsize=(9, 5))
    c = p["curve"]
    xs, ys, cis = [x["interval"] for x in c], [x["time"] for x in c], [x["ci"] for x in c]
    ax.plot(xs, ys, marker="o", color=_c("young"), label="Monte-Carlo (intervalle fixe)")
    ax.fill_between(xs, [a - b for a, b in zip(ys, cis)], [a + b for a, b in zip(ys, cis)], color=_c("young"), alpha=0.2)
    mc = [x for x in p["model_curve"] if x["interval"] >= min(xs)]
    ax.plot([x["interval"] for x in mc], [x["H"] for x in mc], color="k", ls="--", lw=1, label="modèle H(K), I = w/K")
    none = next(r for r in p["main"] if r["strategy"] == "aucun")
    ax.axhline(none["time_mean"], color=_c("aucun"), ls=":", label="sans checkpoint (simulé)")
    ax.axvline(p["young"], color=_c("young"), ls=":", lw=1)
    ax.text(p["young"], ax.get_ylim()[1] * 0.97, " Young", color=_c("young"), va="top")
    ax.set(xlabel="Intervalle de checkpoint I (s)", ylabel="Temps de complétion moyen (s)",
           title="Configuration de référence : temps selon l'intervalle")
    ax.grid(alpha=0.3)
    ax.legend()
    files = [_save(fig, test_id, "temps_selon_intervalle")]

    fig, ax = plt.subplots(figsize=(7, 4.5))
    main = p["main"]
    names = [_l(r["strategy"]) for r in main]
    bottom = [30.0] * len(main)
    ax.bar(names, bottom, color="#d1d5db", label="travail utile (30 s)")
    for key, col, lab in (("lost_time", "#dc2626", "travail perdu"), ("checkpoint_time", "#2563eb", "sauvegardes"),
                          ("recovery_time", "#f59e0b", "reprises (ε, δ)")):
        vals = [r[key] for r in main]
        ax.bar(names, vals, bottom=bottom, color=col, label=lab)
        bottom = [a + b for a, b in zip(bottom, vals)]
    ax.set(ylabel="Temps moyen (s)", title="Décomposition du temps de complétion")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3, axis="y")
    files.append(_save(fig, test_id, "decomposition"))
    return files


def sweep(test_id, p):
    rows, param = p["rows"], p["param"]
    series = sorted({r[p["series"]] for r in rows}) if p.get("series") else [None]
    fig, axes = plt.subplots(len(series), 2, figsize=(12, 4.2 * len(series)), squeeze=False)
    for k, sv in enumerate(series):
        rs_all = [r for r in rows if sv is None or r[p["series"]] == sv]
        a1, a2 = axes[k]
        for i, s in enumerate(p["strategies"]):
            rs = sorted((r for r in rs_all if r["strategy"] == s), key=lambda r: r[param])
            xs = [r[param] for r in rs]
            a1.errorbar(xs, [r["time_mean"] for r in rs], yerr=[r["time_ci95"] for r in rs], marker="o", capsize=3,
                        color=_c(s, i), label=_l(s))
            if s != "aucun":
                a2.errorbar(xs, [_nan(r["gain_pct"]) for r in rs], yerr=[_nan(r["gain_ci95"]) for r in rs], marker="o",
                            capsize=3, color=_c(s, i), label=_l(s))
        if "H_Kopt" in rs_all[0]:
            rs = sorted((r for r in rs_all if r["strategy"] == p["strategies"][-1]), key=lambda r: r[param])
            a1.plot([r[param] for r in rs], [r["H_Kopt"] for r in rs], "k--", lw=1, label="modèle H(K*)")
        suffix = f" (η = {sv})" if sv is not None else ""
        a1.set(xlabel=p["label"], ylabel="Temps de complétion moyen (s)", title="Temps ± IC95" + suffix)
        a2.axhline(0, color="k", lw=0.8)
        a2.set(xlabel=p["label"], ylabel="Gain apparié vs sans checkpoint (%)", title="Gain ± IC95" + suffix)
        for a in (a1, a2):
            a.grid(alpha=0.3)
        a1.legend(fontsize=8)
    return [_save(fig, test_id, "balayage")]


def ck_f5(test_id, p):
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.2))
    for ax, key, other, ref, label in ((axes[0], "rollback_cost", "restart_cost", 2.0, "ε, durée de rollback (s)"),
                                       (axes[1], "restart_cost", "rollback_cost", 0.5, "δ, durée de redémarrage (s)")):
        for i, s in enumerate(["aucun", "young"]):
            rs = sorted((r for r in p["rows"] if r["strategy"] == s and r[other] == ref), key=lambda r: r[key])
            ax.errorbar([r[key] for r in rs], [r["time_mean"] for r in rs], yerr=[r["time_ci95"] for r in rs],
                        marker="o", capsize=3, color=_c(s, i), label=_l(s))
        ax.set(xlabel=label, ylabel="Temps de complétion moyen (s)")
        ax.grid(alpha=0.3)
        ax.legend()
    return [_save(fig, test_id, "couts_de_reprise")]


def ck_f6(test_id, p):
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.2))
    for i, eta in enumerate(sorted({r["eta"] for r in p["rows"]})):
        rs = sorted((r for r in p["rows"] if r["eta"] == eta), key=lambda r: r["phi_c"])
        axes[0].plot([r["phi_c"] for r in rs], [r["save_loss_share_pct"] for r in rs], marker="o", color=PALETTE[i],
                     label=f"η = {eta}")
        axes[1].errorbar([r["phi_c"] for r in rs], [_nan(r["gain_pct"]) for r in rs], yerr=[_nan(r["gain_ci95"]) for r in rs],
                         marker="o", capsize=3, color=PALETTE[i], label=f"η = {eta}")
    axes[0].set(xlabel="φc (s)", ylabel="Sauvegardes interrompues par une panne (%)",
                title="Part des sauvegardes perdues (Young)")
    axes[1].axhline(0, color="k", lw=0.8)
    axes[1].set(xlabel="φc (s)", ylabel="Gain apparié (%)", title="Gain de Young vs sans checkpoint")
    for a in axes:
        a.grid(alpha=0.3)
        a.legend()
    return [_save(fig, test_id, "sauvegardes_interrompues")]


def ck_v1(test_id, p):
    etas = sorted({r["eta"] for r in p["rows"]})
    ps = sorted({r["p_rollback"] for r in p["rows"]})
    grid = [[next(r["model_error_pct"] for r in p["rows"] if r["eta"] == e and r["p_rollback"] == q) for e in etas]
            for q in ps]
    lim = max(abs(v) for row in grid for v in row)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    im = ax.imshow(grid, cmap="RdBu_r", vmin=-lim, vmax=lim, aspect="auto")
    ax.set_xticks(range(len(etas)), etas)
    ax.set_yticks(range(len(ps)), ps)
    for i in range(len(ps)):
        for j in range(len(etas)):
            ax.text(j, i, f"{grid[i][j]:+.0f} %", ha="center", va="center", fontsize=9)
    ax.set(xlabel="η (s⁻¹)", ylabel="p", title="Écart modèle H(K*) − Monte-Carlo (en % du simulé)")
    fig.colorbar(im, ax=ax)
    return [_save(fig, test_id, "ecart_modele")]


# ---------------------------------------------------------------------------- GC
def gc_bars(test_id, p):
    fig, ax = plt.subplots(figsize=(7, 4.2))
    agg = p["agg"]
    ax.bar([p["labels"].get(a["strategy"], a["strategy"]) for a in agg], [_m(a[p["metric"]]) for a in agg],
           yerr=[_ci(a[p["metric"]]) for a in agg], capsize=4, color=[_c(a["strategy"], i) for i, a in enumerate(agg)])
    ax.set(ylabel=p["ylabel"], title="GP checkpointé sans panne")
    ax.grid(alpha=0.3, axis="y")
    return [_save(fig, test_id, "surcout_sans_panne")]


def gc_f1(test_id, p):
    rows = p["rows"]
    base = {r["run"]: r for r in rows if r["strategy"] == "aucun"}
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    for ax, s in zip(axes, ["young", "génération"]):
        rs = [r for r in rows if r["strategy"] == s]
        x = [base[r["run"]]["sim_time"] for r in rs]
        y = [r["sim_time"] for r in rs]
        ax.scatter(x, y, s=10, alpha=0.6, color=_c(s))
        hi = max(x + y)
        lo = max(min(x + y), 1e-3)
        ax.plot([lo, hi], [lo, hi], "k--", lw=1, label="même temps")
        ax.set(xscale="log", yscale="log", xlabel="Temps CVM sans checkpoint (s)",
               ylabel=f"Temps CVM avec {_l(s)} (s)", title=f"{_l(s)} : un point par run apparié")
        ax.text(0.03, 0.95, "sous la diagonale : le checkpoint fait gagner du temps", transform=ax.transAxes,
                fontsize=8, va="top")
        ax.grid(alpha=0.3, which="both")
        ax.legend(loc="lower right")
    files = [_save(fig, test_id, "runs_apparies")]

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.2))
    agg = p["agg"]
    names = [_l(a["strategy"]) for a in agg]
    for ax, key, lab in ((axes[0], "time", "Temps CVM moyen (s)"), (axes[1], "recomputed", "Évaluations recalculées")):
        ax.bar(names, [_m(a[key]) for a in agg], yerr=[_ci(a[key]) for a in agg], capsize=4,
               color=[_c(a["strategy"], i) for i, a in enumerate(agg)])
        ax.set(ylabel=lab)
        ax.tick_params(axis="x", labelsize=8)
        ax.grid(alpha=0.3, axis="y")
    axes[0].axhline(_m(p["ref_time"]), color="k", ls="--", lw=1, label="sans panne")
    axes[0].legend()
    files.append(_save(fig, test_id, "moyennes"))
    return files


def gc_sweep(test_id, p):
    agg, param = p["agg"], p["param"]
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.2))
    for i, s in enumerate(p["strategies"]):
        rs = sorted((a for a in agg if a["strategy"] == s), key=lambda a: a[param])
        xs = [a[param] for a in rs]
        axes[0].errorbar(xs, [_m(a["time"]) for a in rs], yerr=[_ci(a["time"]) for a in rs], marker="o", capsize=3,
                         color=_c(s, i), label=_l(s))
        if s != "aucun":
            for ax, key in ((axes[1], "gain_time"), (axes[2], "gain_recomputed")):
                ax.errorbar(xs, [_nan(a[key] and a[key]["gain_pct"]) for a in rs],
                            yerr=[_nan(a[key] and a[key]["ci95_pct"]) for a in rs], marker="o",
                            capsize=3, color=_c(s, i), label=_l(s))
    axes[0].set(xlabel=p["label"], ylabel="Temps CVM moyen (s)", title="Temps ± IC95")
    axes[1].set(xlabel=p["label"], ylabel="Gain apparié (%)", title="Gain en temps")
    axes[2].set(xlabel=p["label"], ylabel="Gain apparié (%)", title="Gain en évaluations recalculées")
    for a in axes:
        a.grid(alpha=0.3)
        a.legend(fontsize=8)
    for a in axes[1:]:
        a.axhline(0, color="k", lw=0.8)
    return [_save(fig, test_id, "balayage")]


PLOTTERS = {"gp_n1": gp_n1, "gp_n2": gp_n2, "by_level": by_level, "bars": bars, "gp_f1": gp_f1,
            "ck_n1": ck_n1, "ck_f1": ck_f1, "sweep": sweep, "ck_f5": ck_f5, "ck_f6": ck_f6, "ck_v1": ck_v1,
            "gc_bars": gc_bars, "gc_f1": gc_f1, "gc_sweep": gc_sweep}


# ---------------------------------------------------------------------------- réalisme et comparaisons
def gc_m1(test_id, p):
    pops = p["pops"]
    st = {int(k): v for k, v in p["stats"].items()}
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.2))
    for key, lab, col in (("size_kb", "JSON", "#2563eb"), ("gzip_kb", "JSON compressé (gzip)", "#059669")):
        axes[0].errorbar(pops, [_m(st[q][key]) for q in pops], yerr=[_ci(st[q][key]) for q in pops], marker="o",
                         capsize=3, color=col, label=lab)
    axes[0].set(xlabel="Taille de la population", ylabel="Taille de l'état sauvegardé (Ko)", title="Taille du checkpoint GP")
    for key, lab, col in (("save_ms", "sauvegarde (disque local)", "#2563eb"), ("restore_ms", "restauration", "#f59e0b"),
                          ("transfer_100mbit_ms", "transfert 100 Mbit/s", "#7c3aed"), ("generation_ms", "une génération GP", "#6b7280")):
        axes[1].errorbar(pops, [_m(st[q][key]) for q in pops], yerr=[_ci(st[q][key]) for q in pops], marker="o",
                         capsize=3, color=col, label=lab)
    axes[1].axhline(500, color="#dc2626", ls="--", lw=1, label="φc supposé dans l'article (500 ms)")
    axes[1].set(xlabel="Taille de la population", ylabel="Durée (ms)", yscale="log", title="Temps réels mesurés")
    axes[2].errorbar(pops, [100 * _m(st[q]["save_over_generation"]) for q in pops],
                     yerr=[100 * _ci(st[q]["save_over_generation"]) for q in pops], marker="o", capsize=3, color="#2563eb")
    axes[2].set(xlabel="Taille de la population", ylabel="Sauvegarde / génération (%)",
                title="Surcoût d'une sauvegarde par génération")
    for a in axes:
        a.grid(alpha=0.3, which="both")
    axes[0].legend(fontsize=8)
    axes[1].legend(fontsize=7)
    return [_save(fig, test_id, "cout_reel_sauvegarde")]


def ck_r1(test_id, p):
    rows, mt, wk, hu = p["rows"], p["mtbfs"], p["works"], p["human"]
    fig, axes = plt.subplots(1, len(p["phis"]), figsize=(6 * len(p["phis"]), 5.4), sharey=True)
    for n, (ax, pc) in enumerate(zip(axes, p["phis"])):
        grid = []
        for x in mt:
            line = []
            for w in wk:
                r = next(r for r in rows if r["mtbf_s"] == x and r["work_s"] == w and r["phi_c"] == pc)
                line.append(float("nan") if r["gain_pct"] is None else r["gain_pct"])
            grid.append(line)
        im = ax.imshow(grid, cmap="RdYlGn", vmin=-20, vmax=100, aspect="auto", origin="lower")
        for i in range(len(mt)):
            for j in range(len(wk)):
                v = grid[i][j]
                ax.text(j, i, "—" if v != v else f"{v:.0f}", ha="center", va="center", fontsize=8)
        ax.set_xticks(range(len(wk)), [hu[str(w)] for w in wk])
        ax.set_yticks(range(len(mt)), [hu[str(x)] for x in mt])
        ax.set(xlabel="Durée de la tâche sans panne", title=f"Gain du checkpoint (%), φc = {pc} s")
        if n == 0:
            ax.set_ylabel("MTBF de la CVM")
        ax.plot(-0.33, -0.3, marker="*", color="k", ms=11, ls="none", label="configuration de l'article")
    axes[0].legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), fontsize=8, frameon=False)
    fig.colorbar(im, ax=axes, shrink=0.8, label="gain (%)")
    out = plots_dir(test_id)
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / "carte_rentabilite.png", dpi=140, bbox_inches="tight")
    plt.close(fig)
    return ["carte_rentabilite.png"]


def gc_f6(test_id, p):
    agg = p["agg"]
    names = [_l(a["strategy"]) for a in agg]
    cols = [_c(a["strategy"], i) for i, a in enumerate(agg)]
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.2))
    for ax, key, lab in ((axes[0], "time", "Temps de complétion moyen (s)"), (axes[1], "cvm", "CVM·s consommées"),
                         (axes[2], "recomputed", "Évaluations recalculées")):
        ax.bar(names, [_m(a[key]) for a in agg], yerr=[_ci(a[key]) for a in agg], capsize=4, color=cols)
        ax.set(ylabel=lab)
        ax.tick_params(axis="x", labelsize=8, rotation=15)
        ax.grid(alpha=0.3, axis="y")
    fig.suptitle("GP sous pannes : checkpoint (1 CVM) contre redondance (2 CVM)")
    return [_save(fig, test_id, "checkpoint_contre_redondance")]


PLOTTERS.update({"gc_m1": gc_m1, "ck_r1": ck_r1, "gc_f6": gc_f6})


def render(test_id, plot_spec):
    """Dessine les graphiques d'un test ; retourne la liste des fichiers (vide si rien à dessiner)."""
    if not HAVE_MPL or not plot_spec or plot_spec.get("kind") in (None, "none"):
        return []
    for f in plots_dir(test_id).glob("*.png") if plots_dir(test_id).exists() else []:
        f.unlink()
    return PLOTTERS[plot_spec["kind"]](test_id, plot_spec)


# ---------------------------------------------------------------------------- AR : protocole de l'article
def ar_signals(test_id, p):
    fig, ax = plt.subplots(figsize=(7.5, 4))
    for i, (name, c) in enumerate(p["curves"].items()):
        ax.plot(c["t"], c[p["signal"]], label=name, color=PALETTE[i % len(PALETTE)], lw=1.4)
    if p.get("vline") is not None:
        ax.axvline(p["vline"], color="#6b7280", ls=":", lw=1)
    ax.set_xlabel("Temps (s)")
    ax.set_ylabel(p["ylabel"])
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    return [_save(fig, test_id, p["name"])]


def ar_bars(test_id, p):
    import numpy as np
    x = np.arange(len(p["labels"]))
    leg = p.get("legend", ("Article", "Campagne"))
    fig, ax = plt.subplots(figsize=(7.5, 4))
    ax.bar(x - 0.2, p["article"], 0.4, label=leg[0], color="#9ca3af")
    ax.bar(x + 0.2, p["campagne"], 0.4, label=leg[1], color="#2563eb")
    ax.set_xticks(x, p["labels"], fontsize=8)
    ax.set_ylabel(p["ylabel"])
    ax.grid(alpha=0.3, axis="y")
    ax.legend(fontsize=8)
    return [_save(fig, test_id, p["name"])]


def ar_lines(test_id, p):
    fig, ax = plt.subplots(figsize=(7, 4))
    for i, (name, ys) in enumerate(p["series"].items()):
        ax.plot(p["x"], ys, "o-", label=name, color=PALETTE[i % len(PALETTE)])
    if p.get("hline") is not None:
        ax.axhline(p["hline"], color="#6b7280", ls="--", lw=1, label="sans checkpoint")
    ax.set_xlabel(p["xlabel"])
    ax.set_ylabel(p["ylabel"])
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    return [_save(fig, test_id, p["name"])]


def gp_n7(test_id, p):
    import numpy as np
    keys = p["keys"]
    fig, axes = plt.subplots(1, len(keys), figsize=(4.2 * len(keys), 4))
    x = np.arange(len(p["plants"]))
    for ax, k in zip(axes, keys):
        for j, m in enumerate(("GP", "PID-DE")):
            s = [p["stats"][f"{pl} | {m}"][k] for pl in p["plants"]]
            ax.bar(x + (j - 0.5) * 0.4, [_m(v) for v in s], 0.4, yerr=[_ci(v) for v in s], capsize=3,
                   label=m, color=_c(m))
        ax.set_xticks(x, [pl.split(" (")[0] for pl in p["plants"]], rotation=15, fontsize=8)
        ax.set_title(p["labels"][k])
        ax.grid(alpha=0.3, axis="y")
        if k in ("energy", "chatter_noise"):
            ax.set_yscale("log")
    axes[0].legend(fontsize=8)
    return [_save(fig, test_id, "autres_procedes")]


def gc_b1(test_id, p):
    fig, ax = plt.subplots(figsize=(7, 4))
    for s in ("aucun", "young"):
        ser = p["series"][s]
        ax.errorbar(p["etas"], [v["mean"] for v in ser], yerr=[v["ci"] for v in ser], fmt="o-", capsize=3,
                    color=_c(s), label=f"{_l(s)} (moyenne)")
        ax.plot(p["etas"], [v["p99"] for v in ser], ls="--", color=_c(s), label=f"{_l(s)} (99ᵉ centile)")
    ax.set_xlabel("Taux de panne η (s⁻¹)")
    ax.set_ylabel("Erreur de suivi supplémentaire (IAE)")
    ax.set_yscale("symlog", linthresh=1.0)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    return [_save(fig, test_id, "erreur_suivi_delai")]


PLOTTERS.update({"ar_signals": ar_signals, "ar_bars": ar_bars, "ar_lines": ar_lines, "gp_n7": gp_n7,
                 "gc_b1": gc_b1})


def gc_reopt(test_id, p):
    by = {}
    for r in p["rows"]:
        by.setdefault(r["strategy"], {})[r["run"]] = r
    runs = sorted(by["aucun"])
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for ax, k, lab in ((axes[0], "deploy_time", "Temps jusqu'au déploiement (s)"),
                       (axes[1], "excess_iae", "Erreur de suivi supplémentaire (IAE)")):
        a = [by["aucun"][i][k] for i in runs]
        b = [by["young"][i][k] for i in runs]
        ax.scatter(a, b, s=8, alpha=0.6, color=_c("young"))
        lo, hi = max(min(a + b), 1e-3), max(a + b)
        ax.plot([lo, hi], [lo, hi], "k--", lw=0.8)
        if k == "deploy_time":
            ax.set_xscale("log"), ax.set_yscale("log")
        else:
            ax.set_xscale("symlog", linthresh=1.0), ax.set_yscale("symlog", linthresh=1.0)
            lo = min(a + b)
        ax.set_xlabel(f"Sans checkpoint — {lab}")
        ax.set_ylabel("Avec checkpoint (Young)")
        ax.grid(alpha=0.3, which="both")
    return [_save(fig, test_id, "reoptimisation")]


PLOTTERS.update({"gc_reopt": gc_reopt})
