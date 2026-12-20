"""Outils partagés par la campagne de tests de performance.

- emplacement unique des résultats : edge_control/resultats_tests/<ID>/ (données, synthèse, graphiques) ;
- profils : « rapide » (vérifier que tout tourne, quelques minutes) et « complet » (valeurs à publier) ;
- plant et lois de l'article, simulation d'un scénario, coût θ ;
- exécution de GP / PID-DE, avec ou sans checkpoint (CheckpointedExecutor) ;
- statistiques (moyenne, IC à 95 %, gains appariés) et exécution parallèle.

Le dossier des résultats peut être déplacé avec la variable d'environnement EDGE_CAMPAIGN_DIR.
"""
import csv
import json
import math
import os
import random
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from app.modules.algorithms.catalog import PIDDifferentialEvolution
from app.modules.checkpoint.executor import CheckpointedExecutor, CheckpointParams
from app.modules.control_law import Node, parse, pid_tree, terminals_for
from app.modules.cost import evaluate_cost
from app.modules.gp import GPConfig, GPEngine
from app.modules.plants import dynamics as dyn
from app.modules.scenarios import metrics as scenario_metrics

# ---------------------------------------------------------------------------- emplacements
CAMPAIGN_DIR = Path(__file__).resolve().parent
RESULTS_DIR = CAMPAIGN_DIR.parent / "resultats_tests"


def base_dir():
    """Répertoire unique des résultats : edge_control/resultats_tests."""
    return Path(os.environ.get("EDGE_CAMPAIGN_DIR", RESULTS_DIR))


def results_dir(test_id=None):
    d = base_dir()
    return d / test_id if test_id else d


def plots_dir(test_id=None):
    """Les graphiques d'un test sont rangés avec ses données."""
    return results_dir(test_id)


# ---------------------------------------------------------------------------- profils
PROFILES = {
    # quelques minutes : vérifie que chaque test s'exécute et produit ses fichiers
    "rapide": {
        "gp_seeds": 4, "gp_pop": 20, "gp_generations": 15, "de_pop": 10, "de_iterations": 10,
        "noise_seeds": 3, "mc_runs": 100, "mc_sweep_runs": 60,
        "gc_runs": 12, "gc_sweep_runs": 6,
        # campagne « GP et ses variantes »
        "v_seeds": 3, "v_pop": 16, "v_generations": 10, "budget_evals": 400, "cases": 6, "hp_seeds": 2,
        "reopt_runs": 3, "reopt_generations": 6, "ck_runs": 4, "exact_runs": 2, "robust_seeds": 2,
        "other_seeds": 2, "long_horizon": 60.0,
    },
    # paramètres de l'article ; répétitions suffisantes pour des IC étroits (300 runs pour GP + pannes)
    "complet": {
        "gp_seeds": 30, "gp_pop": 40, "gp_generations": 50, "de_pop": 20, "de_iterations": 30,
        "noise_seeds": 20, "mc_runs": 2000, "mc_sweep_runs": 1000,
        "gc_runs": 300, "gc_sweep_runs": 300,
        # campagne « GP et ses variantes » (paramètres de l'article : population 40, 50 générations)
        "v_seeds": 30, "v_pop": 40, "v_generations": 50, "budget_evals": 3000, "cases": 20, "hp_seeds": 15,
        "reopt_runs": 30, "reopt_generations": 15, "ck_runs": 100, "exact_runs": 10, "robust_seeds": 10,
        "other_seeds": 10, "long_horizon": 200.0,
    },
}

# ---------------------------------------------------------------------------- plant et lois de l'article
PLANT = {"kind": "mass_spring", "params": {"m": 1.0, "k": 2.0, "c": 0.3},
         "reference": 1.0, "steps": 200, "dt": 0.05, "cost_fn": "quadratic", "epsilon": 0.01}

# tâche de calcul de la section 5.4 : 60 000 MI sur une CVM de 2 000 MIPS → 30 s
TASK = {"lg": 60000.0, "mips": 2000.0, "units": 60}
CKPT_REF = {"eta": 0.05, "phi_c": 0.5, "p_rollback": 0.9, "rollback_cost": 0.5, "restart_cost": 2.0}

ARTICLE_LAWS = {
    "PID article": pid_tree(6.35, 2.63, 2.47),
    "PID-DE article": pid_tree(7.232319, 2.741411, 3.408932),
    "GP article (21)": parse("cos(log(a0*(a1-2.018)+e)) + exp(sin(2*e-2.018*a1))"),
}

METHODS = ["GP", "PID-DE"]  # méthodes optimisées (une loi par graine)


def plant_dynamics():
    return dyn.build(PLANT["kind"], dict(PLANT["params"]))


def theta(tree, noise=0.0, seed=0):
    """Coût θ (équation 5) d'une loi sur le plant de l'article."""
    d = plant_dynamics()
    alphas, sigmas = d.simulate(tree.compile(), PLANT["reference"], PLANT["steps"], PLANT["dt"],
                                noise, random.Random(seed))
    if len(alphas) < PLANT["steps"]:
        return 1e6
    return evaluate_cost(PLANT["cost_fn"], alphas, sigmas, PLANT["reference"], PLANT["epsilon"], PLANT["dt"])[0]


def scenario_metrics_for(tree, scenario, seed=0):
    """Indicateurs (IAE, dépassement, énergie, chatter, dérive en panne…) d'une loi dans un scénario."""
    d = plant_dynamics()
    dt = PLANT["dt"]
    sc = {"duration": 10.0, "reference": PLANT["reference"], **scenario}
    out = d.run_scenario(
        tree.compile(), int(round(sc["duration"] / dt)), dt, reference=sc["reference"],
        disturbances=[(x["t"], x["amplitude"]) for x in sc.get("disturbances", [])],
        failures=[(x["t"], x["duration"]) for x in sc.get("failures", [])],
        fail_mode=sc.get("fail_mode", "hold"), noise=sc.get("noise", 0.0), rng=random.Random(seed),
        sigma_limit=sc.get("sigma_limit") or dyn.SIGMA_LIMIT, deriv_filter=sc.get("deriv_filter") or 0.0)
    m = scenario_metrics.compute(out, sc, dt)
    m["diverged"] = bool(out["diverged"])
    return m, out


def theta_scenario(tree, sigma_limit=None, deriv_filter=0.0, noise=0.0, seed=0):
    """θ d'une loi avec une saturation d'actionneur et/ou une dérivée filtrée (sinon identique à theta)."""
    d = plant_dynamics()
    out = d.run_scenario(tree.compile(), PLANT["steps"], PLANT["dt"], reference=PLANT["reference"], noise=noise,
                         rng=random.Random(seed), sigma_limit=sigma_limit or dyn.SIGMA_LIMIT,
                         deriv_filter=deriv_filter)
    if out["diverged"] or len(out["alpha"]) < PLANT["steps"]:
        return 1e6
    return evaluate_cost(PLANT["cost_fn"], out["alpha"], out["sigma"], PLANT["reference"], PLANT["epsilon"],
                         PLANT["dt"])[0]


# ---------------------------------------------------------------------------- évaluateur compteur
class CountingEvaluator:
    """évaluateur(tree, seed) → θ, avec un compteur qui n'est PAS restauré par un checkpoint.

    total − évaluations utiles (restaurées avec l'état) = évaluations recalculées après pannes.
    """

    def __init__(self, noise=0.0):
        self.total = 0
        self.noise = noise

    def __call__(self, tree, seed):
        self.total += 1
        return theta(tree, self.noise, seed)


class GPUnitTask:
    """Contrat de tâche de CheckpointedExecutor : une unité = initialisation, puis une génération GP."""

    def __init__(self, engine, variable_time=False):
        self.engine = engine
        if variable_time:                       # durée d'unité = évaluations × time_per_eval (exécuteur)
            self.last_unit_evaluations = 0

    @property
    def done(self):
        return self.engine.done

    def step(self):
        before = self.engine.evaluations
        if not self.engine.population:
            self.engine.initialize()
        else:
            self.engine.step()
        if hasattr(self, "last_unit_evaluations"):
            self.last_unit_evaluations = self.engine.evaluations - before

    def remaining_units(self):
        e = self.engine
        return (e.cfg.max_generations - e.generation) + (0 if e.population else 1)

    def snapshot(self):
        # copie profonde sérialisée : la SVM stocke un état figé, pas une référence vivante
        return json.loads(json.dumps(self.engine.snapshot()))

    def restore(self, snap):
        self.engine.restore(json.loads(json.dumps(snap)))


def gp_config(profile, seed, **over):
    cfg = {"pop_size": profile["gp_pop"], "max_generations": profile["gp_generations"], "seed": seed}
    cfg.update(over)
    return GPConfig.from_dict(cfg)


def run_gp(cfg, ck_params=None, pid_terms=False):
    """Exécute GP, éventuellement sous l'exécuteur checkpointé. Retourne loi, θ et statistiques."""
    ev = CountingEvaluator()
    engine = GPEngine(cfg, ev, terminals_for(2, pid_terms=pid_terms))
    stats = {}
    if ck_params is None:
        while not engine.done:
            if not engine.population:
                engine.initialize()
            else:
                engine.step()
    else:
        stats = CheckpointedExecutor(ck_params).run(GPUnitTask(engine))
    return {
        "law": engine.best.to_dict(), "law_text": str(engine.best), "theta": engine.best_cost,
        "generations": engine.generation, "stop_reason": engine.stop_reason,
        "evaluations_useful": engine.evaluations, "evaluations_total": ev.total,
        "evaluations_recomputed": max(0, ev.total - engine.evaluations),
        "history": [h.get("best") if isinstance(h, dict) else h for h in engine.history],
        "stats": stats,
    }


def run_pid_de(profile, seed):
    algo = PIDDifferentialEvolution({"pop_size": profile["de_pop"], "iterations": profile["de_iterations"],
                                     "seed": seed}, CountingEvaluator(), terminals_for(2))
    algo.run()
    return {"law": algo.best.to_dict(), "law_text": str(algo.best), "theta": algo.best_cost,
            "generations": algo.generation, "stop_reason": algo.stop_reason}


def ck_params(**over):
    """CheckpointParams de la tâche de référence (unit_time = durée totale / unités)."""
    c = {**CKPT_REF, "unit_time": TASK["lg"] / TASK["mips"] / TASK["units"],
         "final_checkpoint": False, "max_failures": 5000, "seed": 7}
    c.update(over)
    return CheckpointParams(**c)


def law_from(d):
    return Node.from_dict(d)


# ---------------------------------------------------------------------------- statistiques
Z95 = 1.96


def mean_ci(values):
    vals = [v for v in values if v is not None and isinstance(v, (int, float)) and math.isfinite(v)]
    n = len(vals)
    if n == 0:
        return {"mean": None, "sd": None, "ci95": None, "n": 0}
    m = sum(vals) / n
    sd = math.sqrt(sum((v - m) ** 2 for v in vals) / (n - 1)) if n > 1 else 0.0
    return {"mean": m, "sd": sd, "ci95": Z95 * sd / math.sqrt(n) if n > 1 else 0.0, "n": n}


def paired_gain(ref, cand):
    """Gain relatif (%) de `cand` par rapport à `ref`, apparié élément par élément, avec IC à 95 %."""
    pairs = [(a, b) for a, b in zip(ref, cand) if a is not None and b is not None]
    if not pairs:
        return {"gain_pct": None, "ci95_pct": None, "n": 0}
    base = sum(a for a, _ in pairs) / len(pairs)
    if base == 0:
        return {"gain_pct": None, "ci95_pct": None, "n": len(pairs)}
    d = mean_ci([a - b for a, b in pairs])
    return {"gain_pct": 100 * d["mean"] / base, "ci95_pct": 100 * d["ci95"] / base, "n": len(pairs)}


def fmt_ci(s, digits=2):
    if s is None or s.get("mean") is None:
        return "—"
    return f"{s['mean']:.{digits}f} ± {s['ci95']:.{digits}f}"


def fmt_gain(g, digits=1):
    if g is None or g.get("gain_pct") is None:
        return "—"
    return f"{g['gain_pct']:.{digits}f} ± {g['ci95_pct']:.{digits}f} %"


# ---------------------------------------------------------------------------- parallélisme
def pmap(fn, items, jobs=1):
    """map(fn, items) en parallèle (processus) si jobs > 1 ; fn doit être une fonction de module."""
    items = list(items)
    if jobs <= 1 or len(items) <= 1:
        return [fn(x) for x in items]
    with ProcessPoolExecutor(max_workers=jobs) as ex:
        return list(ex.map(fn, items, chunksize=max(1, len(items) // (jobs * 8))))


# ---------------------------------------------------------------------------- écriture des résultats
def _clean(v):
    if isinstance(v, float) and not math.isfinite(v):
        return None
    if isinstance(v, dict):
        return {k: _clean(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_clean(x) for x in v]
    return v


def write_csv(path, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    keys = []
    for r in rows:
        keys += [k for k in r if k not in keys]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: (json.dumps(v) if isinstance(v, (dict, list)) else v) for k, v in r.items()})


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(_clean(data), indent=2, ensure_ascii=False), encoding="utf-8")


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)
