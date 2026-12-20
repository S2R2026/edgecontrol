import math
from dataclasses import replace

from flask import Blueprint, flash, render_template, request

from app.core.security import login_required
from . import model
from .executor import CheckpointParams
from .montecarlo import CounterTask, mean_ci, monte_carlo, paired_gain  # noqa: F401

bp = Blueprint("checkpoint", __name__, template_folder="templates")


DEFAULTS = {"lg": 60000.0, "mips": 2000.0, "units": 60, "eta": 0.02, "phi_c": 0.5,
            "p_rollback": 0.9, "rollback_cost": 0.5, "restart_cost": 2.0}


@bp.route("/", methods=["GET", "POST"])
@login_required
def calculator():
    f = dict(DEFAULTS)
    result = None
    if request.method == "POST":
        try:
            for k in f:
                f[k] = type(DEFAULTS[k])(request.form.get(k, DEFAULTS[k]))
            if (not all(math.isfinite(v) for v in f.values()) or f["lg"] <= 0 or
                f["mips"] <= 0 or f["units"] < 1 or f["units"] > 100000 or
                f["eta"] < 0 or f["phi_c"] < 0 or f["rollback_cost"] < 0 or
                f["restart_cost"] < 0 or not 0 <= f["p_rollback"] <= 1):
                raise ValueError("Paramètres hors domaine.")
            work = f["lg"] / f["mips"]                             # éq. (1)
            unit = work / f["units"]
            if f["eta"] * unit > 2:
                raise ValueError("Unité trop longue par rapport au taux de panne : augmentez le nombre d’unités.")
            args = (f["eta"], f["phi_c"], f["p_rollback"], f["rollback_cost"], f["restart_cost"])
            k_opt, h_opt = model.optimal_k(work, *args)
            k_best, h_best = model.best_strategy(work, *args)        # K = 0 : ne pas checkpointer
            h_none = model.expected_time_without_checkpoint(work, f["eta"], f["restart_cost"])
            i_young = model.optimal_interval(1 / f["eta"], f["phi_c"]) if f["eta"] > 0 else float("inf")
            base = CheckpointParams(unit_time=unit, phi_c=f["phi_c"], eta=f["eta"], p_rollback=f["p_rollback"],
                                    rollback_cost=f["rollback_cost"], restart_cost=f["restart_cost"],
                                    final_checkpoint=False)
            mc_young = monte_carlo(f["units"], base)
            mc_kopt = monte_carlo(f["units"], replace(base, interval=work / k_opt))
            mc_none = monte_carlo(f["units"], replace(base, enabled=False, max_failures=5000))
            result = {
                "work": work, "unit": unit, "k_opt": k_opt, "h_opt": h_opt,
                "k_best": k_best, "h_best": h_best, "h_none": h_none,
                "i_opt": work / k_opt, "i_young": i_young,
                "curve": model.h_curve(work, *args, k_max=min(80, max(10, k_opt * 3))),
                "mc_young": mc_young, "mc_kopt": mc_kopt, "mc_none": mc_none,
                "gain_young": paired_gain(mc_none, mc_young),
                "gain_kopt": paired_gain(mc_none, mc_kopt),
            }
        except (ValueError, RuntimeError) as e:
            flash(str(e), "danger")
    return render_template("checkpoint/calculator.html", f=f, r=result)
