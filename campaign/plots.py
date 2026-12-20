"""Graphiques de la campagne : un PNG par test, rangé avec ses données (resultats_tests/<ID>/).

Chaque graphique est construit à partir de la clé « plot » de resultats_tests/<ID>/summary.json : il peut
donc être régénéré sans relancer le test (lancer_tests … --plots-only). matplotlib est facultatif.

Formes disponibles (clé « kind ») :
  boxes   — boîtes par configuration pour plusieurs indicateurs (data[indicateur][groupe] = valeurs) ;
  lines   — un ou plusieurs panneaux de courbes (series[nom] = {x, y}) ;
  bars    — un ou plusieurs panneaux de barres groupées (series[nom] = {values, err}) ;
  scatter — nuage de points coloré ;
  heat    — carte de chaleur (lignes × colonnes) avec marques de significativité.
"""
import math

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    HAVE_MPL = True
except ImportError:  # pragma: no cover
    HAVE_MPL = False

from .common import plots_dir

PALETTE = ["#4b5563", "#2563eb", "#dc2626", "#059669", "#7c3aed", "#f59e0b", "#0891b2", "#db2777", "#65a30d"]
FIXED = {"GP": "#4b5563", "GP-M": "#2563eb", "GP-R": "#dc2626", "GP-C": "#059669", "GP-MR": "#7c3aed",
         "GP-MC": "#0891b2", "GP-CR": "#f59e0b", "GP-MCR": "#db2777", "PID-DE": "#9ca3af"}


def _c(name, i=0):
    key = str(name).split(" (")[0]
    return FIXED.get(key, PALETTE[i % len(PALETTE)])


def _ls(name):
    n = str(name)
    return "--" if "(froid)" in n else (":" if "(population)" in n else "-")


def _ok(v):
    return v is not None and isinstance(v, (int, float)) and math.isfinite(v)


def _save(fig, test_id, name):
    out = plots_dir(test_id)
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{name}.png"
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)
    return path.name


def _grid(n):
    cols = min(3, n)
    rows = (n + cols - 1) // cols
    return rows, cols


def boxes(test_id, p):
    metrics, groups = p["metrics"], p["groups"]
    r, c = _grid(len(metrics))
    fig, axes = plt.subplots(r, c, figsize=(4.6 * c, 3.6 * r), squeeze=False)
    for ax, m in zip(axes.flat, metrics):
        data = [[v for v in p["data"][m].get(g, []) if _ok(v)] or [float("nan")] for g in groups]
        bp = ax.boxplot(data, patch_artist=True, widths=0.55, showfliers=True)
        for i, (patch, g) in enumerate(zip(bp["boxes"], groups)):
            patch.set_facecolor(_c(g, i))
            patch.set_alpha(0.45)
        ax.set_xticks(range(1, len(groups) + 1), groups, rotation=45 if len(groups) > 4 else 0, fontsize=8)
        ax.set_title(p.get("labels", {}).get(m, m), fontsize=10)
        ax.grid(alpha=0.3)
    for ax in list(axes.flat)[len(metrics):]:
        ax.axis("off")
    fig.suptitle(p.get("title", ""), fontsize=11)
    return [_save(fig, test_id, "graphique")]


def lines(test_id, p):
    panels = p["panels"]
    r, c = _grid(len(panels))
    fig, axes = plt.subplots(r, c, figsize=(6.2 * c, 4.2 * r), squeeze=False)
    for ax, pan in zip(axes.flat, panels):
        for i, (name, s) in enumerate(pan["series"].items()):
            pts = [(x, y) for x, y in zip(s["x"], s["y"]) if _ok(x) and _ok(y)]
            if not pts:
                continue
            xs, ys = zip(*pts)
            kw = {"color": _c(name, i), "ls": _ls(name), "lw": 1.6, "label": name}
            if s.get("step"):
                ax.step(xs, ys, where="post", **kw)
            else:
                ax.plot(xs, ys, marker="o" if pan.get("marker") else None, ms=4, **kw)
        if pan.get("hline") is not None:
            ax.axhline(pan["hline"], color="k", ls=":", lw=1, label=pan.get("hlabel"))
        if pan.get("vline") is not None:
            ax.axvline(pan["vline"], color="k", ls=":", lw=1, label=pan.get("vlabel"))
        if pan.get("logx"):
            ax.set_xscale("log")
        if pan.get("logy"):
            ax.set_yscale("log")
        ax.set_title(pan.get("title", ""), fontsize=10)
        ax.set_xlabel(pan.get("xlabel", ""))
        ax.set_ylabel(pan.get("ylabel", ""))
        ax.grid(alpha=0.3)
        ax.legend(fontsize=7, ncol=2)
    for ax in list(axes.flat)[len(panels):]:
        ax.axis("off")
    return [_save(fig, test_id, "graphique")]


def bars(test_id, p):
    panels = p["panels"]
    r, c = _grid(len(panels))
    width = max(5.5, 0.75 * len(panels[0]["categories"]) + 2)
    fig, axes = plt.subplots(r, c, figsize=(width * c, 3.8 * r), squeeze=False)
    for ax, pan in zip(axes.flat, panels):
        cats, series = pan["categories"], pan["series"]
        n = len(series)
        w = 0.8 / max(1, n)
        for i, (name, s) in enumerate(series.items()):
            xs = [j + (i - (n - 1) / 2) * w for j in range(len(cats))]
            vals = [v if _ok(v) else 0 for v in s["values"]]
            colors = [_c(cat, j) for j, cat in enumerate(cats)] if n == 1 else _c(name, i)
            bars_ = ax.bar(xs, vals, w, yerr=s.get("err"), capsize=3, color=colors, alpha=0.8,
                           label=name if n > 1 else None)
            for b, h in zip(bars_, pan.get("hatch") or []):
                if h:
                    b.set_hatch("//")
                    b.set_alpha(0.4)
        if pan.get("hline") is not None:
            ax.axhline(pan["hline"], color="k", ls="--", lw=1, label=pan.get("hlabel"))
        ax.set_xticks(range(len(cats)), cats, rotation=30 if len(cats) > 4 else 0, fontsize=8)
        ax.set_title(pan.get("title", ""), fontsize=10)
        ax.set_ylabel(pan.get("ylabel", ""))
        ax.grid(alpha=0.3, axis="y")
        if n > 1 or pan.get("hline") is not None:
            ax.legend(fontsize=7)
    for ax in list(axes.flat)[len(panels):]:
        ax.axis("off")
    fig.suptitle(p.get("title", ""), fontsize=11)
    return [_save(fig, test_id, "graphique")]


def scatter(test_id, p):
    fig, ax = plt.subplots(figsize=(6, 4.5))
    sc = ax.scatter(p["x"], p["y"], c=p.get("c"), cmap="viridis", s=45, edgecolor="k", lw=0.4)
    if p.get("c"):
        fig.colorbar(sc, ax=ax, label=p.get("clabel", ""))
    if p.get("mark"):
        ax.plot(*p["mark"], marker="*", ms=16, color="#dc2626", ls="none", label="procédé nominal")
        ax.legend(fontsize=8)
    ax.set_xlabel(p.get("xlabel", ""))
    ax.set_ylabel(p.get("ylabel", ""))
    ax.set_title(p.get("title", ""), fontsize=10)
    ax.grid(alpha=0.3)
    return [_save(fig, test_id, "graphique")]


def heat(test_id, p):
    rows, cols, vals = p["rows"], p["cols"], p["values"]
    fig, ax = plt.subplots(figsize=(1.9 * len(cols) + 2, 0.5 * len(rows) + 1.8))
    data = [[v if _ok(v) else 0.0 for v in r] for r in vals]
    im = ax.imshow(data, cmap="RdYlGn", vmin=-1, vmax=1, aspect="auto")
    for i, r in enumerate(vals):
        for j, v in enumerate(r):
            star = "*" if p.get("marks") and p["marks"][i][j] else ""
            ax.text(j, i, f"{v:+.2f}{star}" if _ok(v) else "—", ha="center", va="center", fontsize=8)
    ax.set_xticks(range(len(cols)), cols, fontsize=8, rotation=15)
    ax.set_yticks(range(len(rows)), rows, fontsize=8)
    fig.colorbar(im, ax=ax, label="δ de Cliff")
    ax.set_title(p.get("title", ""), fontsize=10)
    return [_save(fig, test_id, "graphique")]


PLOTTERS = {"boxes": boxes, "lines": lines, "bars": bars, "scatter": scatter, "heat": heat}


def render(test_id, plot_spec):
    """Dessine le(s) graphique(s) d'un test ; retourne la liste des fichiers produits.
    Les graphiques des 41 tests de l'article (partie I) sont dessinés par plots_article.py, inchangé."""
    if not HAVE_MPL or not plot_spec or plot_spec.get("kind") in (None, "none"):
        return []
    kind = plot_spec["kind"]
    if kind in PLOTTERS and (kind != "bars" or "panels" in plot_spec):
        return PLOTTERS[kind](test_id, plot_spec)
    from . import plots_article
    return plots_article.PLOTTERS[kind](test_id, plot_spec)
