"""Exécution d'une campagne : lois × scénarios × répétitions, puis scores et classement.

Score d'un indicateur pour un scénario : 100 pour la meilleure loi, 0 pour la pire
(normalisation min–max, plus petit = meilleur) ; 100 pour toutes si elles sont égales.
Une loi qui diverge ou n'a pas de valeur reçoit 0. Une loi qui « échoue la tâche » (erreur
finale > 20 % de la référence finale) reçoit 0 pour ce scénario et n'entre pas dans la
normalisation : sinon ne rien faire (σ = 0) gagnerait les scénarios qui mesurent l'effort. Score d'un scénario = moyenne de ses
indicateurs ; score global = moyenne des scénarios.
"""
import json
import math
import random
from datetime import datetime, timezone

from app.modules.control_law import Node
from app.modules.cost import evaluate_cost
from app.modules.plants import dynamics as dyn
from app.modules.plants import repository as plants_repo
from . import metrics
from . import repository as repo

MAX_POINTS = 400


def run_scenario(d, law_fn, sc, dt, seed):
    steps = int(sc["duration"] / dt)
    return d.run_scenario(
        law_fn, steps, dt, reference=sc["reference"],
        ref_steps=[(x["t"], x["value"]) for x in sc.get("ref_steps", [])],
        disturbances=[(x["t"], x["amplitude"]) for x in sc.get("disturbances", [])],
        failures=[(x["t"], x["duration"]) for x in sc.get("failures", [])],
        fail_mode=sc.get("fail_mode", "hold"), noise=sc.get("noise", 0.0), rng=random.Random(seed),
        sigma_limit=sc.get("sigma_limit", dyn.SIGMA_LIMIT))


def _stats(values):
    vals = [v for v in values if v is not None and math.isfinite(v)]
    if not vals:
        return None, None
    m = sum(vals) / len(vals)
    sd = math.sqrt(sum((v - m) ** 2 for v in vals) / len(vals)) if len(vals) > 1 else 0.0
    return m, sd


def _downsample(out, dt):
    n = len(out["alpha"])
    stride = max(1, math.ceil(n / MAX_POINTS))
    idx = range(0, n, stride)
    return {"dt": dt * stride, "y": [round(out["alpha"][i][0], 5) for i in idx],
            "s": [round(out["sigma"][i], 5) for i in idx], "ref": [out["ref"][i] for i in idx],
            "down": [1 if out["cvm_down"][i] else 0 for i in idx]}


TASK_TOLERANCE = 0.2


def final_reference(sdef):
    steps = sorted(sdef.get("ref_steps", []), key=lambda x: x["t"])
    return steps[-1]["value"] if steps else sdef["reference"]


def score_campaign(laws, scenarios, cells, info=None):
    """Ajoute score par cellule, scores par loi et classement."""
    for si, sc in enumerate(scenarios):
        ref = max(abs(final_reference(sc["definition"])), 0.1)
        for li in range(len(laws)):
            cell = cells[f"{li}|{si}"]
            err = cell["metrics"].get("steady_error")
            cell["failed"] = bool(cell["diverged"]) or err is None or err > TASK_TOLERANCE * ref
        per_metric = []
        for m in sc["measures"]:
            vals = {li: cells[f"{li}|{si}"]["metrics"].get(m) for li in range(len(laws))
                    if not cells[f"{li}|{si}"]["failed"]}
            vals = {k: v for k, v in vals.items() if v is not None}
            if not vals:
                continue
            if (info or {}).get(m, {}).get("better") == "higher":   # plus haut = meilleur : on inverse
                vals = {k: -v for k, v in vals.items()}
            lo, hi = min(vals.values()), max(vals.values())
            per_metric.append({li: (100.0 if hi - lo < 1e-12 else 100.0 * (hi - vals[li]) / (hi - lo))
                               if li in vals else 0.0 for li in range(len(laws))})
        for li in range(len(laws)):
            cell = cells[f"{li}|{si}"]
            cell["score"] = 0.0 if cell["failed"] else (
                round(sum(p[li] for p in per_metric) / len(per_metric), 1) if per_metric else None)
    ranking = []
    for li, law in enumerate(laws):
        scores = [cells[f"{li}|{si}"]["score"] for si in range(len(scenarios))]
        valid = [s for s in scores if s is not None]
        wins = sum(1 for si in range(len(scenarios))
                   if cells[f"{li}|{si}"]["score"] is not None and cells[f"{li}|{si}"]["score"] >= max(
                       (cells[f"{lj}|{si}"]["score"] or 0) for lj in range(len(laws))) - 1e-9)
        ranking.append({"law": li, "label": law["label"], "score": round(sum(valid) / len(valid), 1) if valid else 0.0,
                        "wins": wins, "diverged": sum(cells[f"{li}|{si}"]["diverged"] for si in range(len(scenarios))),
                        "failed": sum(cells[f"{li}|{si}"]["failed"] for si in range(len(scenarios)))})
    ranking.sort(key=lambda r: -r["score"])
    for i, r in enumerate(ranking):
        r["rank"] = i + 1
    return ranking


def run_campaign(campaign_id):
    camp = repo.get_campaign(campaign_id)
    definition = json.loads(camp["definition"])
    plant = plants_repo.get(camp["plant_id"])
    from app.modules.plants import services as plant_services
    d = plant_services.build_dynamics(plant)
    dt = plant["dt"]
    laws, scenarios = definition["laws"], definition["scenarios"]
    total = sum(len(laws) * sc["definition"].get("repetitions", 1) for sc in scenarios)
    repo.update_campaign(campaign_id, status="running", total=total, progress=0)
    cells, traj, done = {}, {}, 0
    try:
        compiled = [Node.from_dict(l["tree"]).compile() if l["tree"] else (lambda env: 0.0) for l in laws]
        for si, sc in enumerate(scenarios):
            sdef = sc["definition"]
            reps = max(1, min(int(sdef.get("repetitions", 1)), 20))
            for li, law_fn in enumerate(compiled):
                runs, diverged, thetas = [], 0, []
                for rep in range(reps):
                    out = run_scenario(d, law_fn, sdef, dt, seed=rep)
                    if rep == 0:
                        traj[f"{li}|{si}"] = _downsample(out, dt)
                    m = metrics.compute(out, sdef, dt)
                    diverged += 1 if out["diverged"] else 0
                    if not out["diverged"]:
                        thetas.append(evaluate_cost("quadratic", out["alpha"], out["sigma"], sdef["reference"],
                                                    definition.get("epsilon", 0.01), dt)[0])
                    runs.append(m)
                    done += 1
                keys = runs[0].keys()
                mean, std = {}, {}
                for k in keys:
                    mean[k], std[k] = _stats([r[k] for r in runs])
                cells[f"{li}|{si}"] = {"metrics": mean, "std": std, "diverged": diverged, "runs": reps,
                                       "theta": _stats(thetas)[0]}
                repo.update_campaign(campaign_id, progress=done)
        info = metrics.describe(camp["owner_id"])
        ranking = score_campaign(laws, scenarios, cells, info)
        results = {"cells": cells, "traj": traj, "ranking": ranking, "metric_info": info}
        repo.update_campaign(campaign_id, status="done", progress=total, results=json.dumps(results),
                             finished_at=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"))
    except Exception as e:  # noqa: BLE001
        repo.update_campaign(campaign_id, status="failed", error=f"{type(e).__name__}: {e}")
        raise
