"""Exécution d'une expérience (thread de fond).

    plant  ──► CVM allouée ──► GP (Algorithme 1) protégé par l'exécuteur
                                checkpointé (Algorithme 3) ──► états en SVM
                    │
                    └─► meilleure loi σ = C(α) : simulée, signée avec la clé du plant,
                        et associée au plant comme modèle d'apprentissage.
"""
import hashlib
import json
import random

from app.modules.checkpoint import CheckpointedExecutor, CheckpointParams
from app.modules.control_law import Node, terminals_for
from app.modules.cost import evaluate_cost
from app.modules.gp import GPConfig, GPEngine, HybridConfig, make_engine
from app.modules.plants import repository as plants_repo
from app.modules.plants import services as plant_services
from app.modules.vms import services as vms
from . import repository as repo


class Cancelled(Exception):
    pass


class GPTask:
    """Adapte le moteur GP au contrat de tâche de l'exécuteur checkpointé."""

    def __init__(self, engine, exp_id):
        self.engine, self.exp_id = engine, exp_id

    @property
    def done(self):
        return self.engine.done

    def step(self):
        if repo.status(self.exp_id) == "cancelling":
            raise Cancelled()
        if not self.engine.population:
            self.engine.initialize()
            entry = self.engine.history[-1]
        else:
            entry = self.engine.step()
        repo.log_generation(self.exp_id, entry)

    def remaining_units(self):
        e = self.engine
        return (e.cfg.max_generations - e.generation) + (0 if e.population else 1)

    def snapshot(self):
        return self.engine.snapshot()

    def restore(self, snap):
        self.engine.restore(snap)
        repo.truncate_generations(self.exp_id, self.engine.generation if self.engine.population else -1)


def make_evaluator(plant, cost_fn, epsilon):
    dynamics = plant_services.build_dynamics(plant)

    def evaluator(tree, seed):
        law = tree.compile()
        alphas, sigmas = dynamics.simulate(law, plant["reference"], plant["steps"], plant["dt"],
                                           plant["noise"], random.Random(seed))
        if len(alphas) < plant["steps"]:  # divergence → pénalité
            return 1e6
        theta, _, _ = evaluate_cost(cost_fn, alphas, sigmas, plant["reference"], epsilon, plant["dt"])
        return theta
    return evaluator


def run_experiment(exp_id):
    exp = repo.get(exp_id)
    plant = plants_repo.get(exp["plant_id"])
    owner_ref = f"experiment:{exp_id}"
    try:
        repo.update(exp_id, status="running")
        cfg = GPConfig.from_dict(json.loads(exp["gp_params"]))
        dyn = plant_services.build_dynamics(plant)
        seeds = [Node.from_dict(json.loads(plant["learning_model"]))] if plant["learning_model"] else []
        # Compteur externe à l'état checkpointé : il n'est pas restauré après une panne,
        # donc il inclut les évaluations refaites (engine.evaluations, lui, est restauré).
        raw_evaluator = make_evaluator(plant, exp["cost_fn"], exp["epsilon"])
        evaluation_counter = {"total": 0}

        def counted_evaluator(tree, seed):
            evaluation_counter["total"] += 1
            return raw_evaluator(tree, seed)

        gp_raw = json.loads(exp["gp_params"])
        variant = gp_raw.get("variant", "standard") or "standard"
        if variant != "standard" and HybridConfig.from_variant(variant).cbl:
            # CBL : lois des plants les plus proches (base de cas stockée en SVM)
            try:
                params = json.loads(plant["params"]) if plant["params"] else {}
            except (TypeError, ValueError):
                params = {}
            seeds = seeds + [Node.from_dict(json.loads(r["learning_model"]))
                             for _, r in plants_repo.find_similar_models(plant["dynamics"], params, k=3,
                                                                         exclude_id=plant["id"])]
        engine = make_engine(cfg, counted_evaluator, terminals_for(dyn.state_dim), seed_trees=seeds, variant=variant)

        cvm = vms.get_cvm(exp["cvm_id"])
        units = cfg.max_generations + 1
        unit_time = vms.execution_time(exp["task_length"], cvm["mips"]) / units   # éq. (1)
        cp = CheckpointParams(**{**json.loads(exp["ckpt_params"]), "unit_time": unit_time})

        def on_event(kind, t, info):
            repo.log_event(exp_id, kind, round(t, 4), info)
            if kind == "failure":
                vms.mark_failure(cvm["id"])

        executor = CheckpointedExecutor(
            cp,
            save=lambda snap: (vms.store("checkpoint", owner_ref, snap), vms.purge("checkpoint", owner_ref, keep_last=3)),
            load=lambda: vms.load_latest("checkpoint", owner_ref),
            on_event=on_event,
        )
        stats = executor.run(GPTask(engine, exp_id))

        best = engine.best
        alphas, sigmas = dyn.simulate(best.compile(), plant["reference"], plant["steps"], plant["dt"], 0.0)
        theta, th_a, th_s = evaluate_cost(exp["cost_fn"], alphas, sigmas, plant["reference"], exp["epsilon"], plant["dt"])
        stats.update({"theta_alpha": th_a, "theta_sigma": th_s, "theta_noiseless": theta,
                      "evaluations": engine.evaluations, "generations": engine.generation,
                      "evaluations_total": evaluation_counter["total"],
                      "evaluations_recomputed": max(0, evaluation_counter["total"] - engine.evaluations)})

        law_json = json.dumps(best.to_dict())
        signature = vms.sign_command(plant["idp"], hashlib.sha256(law_json.encode()).digest())

        repo.update(
            exp_id, status="done", best_cost=engine.best_cost, best_law=law_json, best_law_str=str(best),
            stop_reason=engine.stop_reason, stats=json.dumps(stats), signature=signature,
            trajectory=json.dumps({"alpha": [a[0] for a in alphas], "sigma": sigmas}),
            finished_at=_now(),
        )
        _maybe_promote_model(plant, best, theta, exp)
        vms.store("model", f"plant:{plant['idp']}", {"law": best.to_dict(), "cost": theta, "experiment": exp_id})
    except Cancelled:
        repo.update(exp_id, status="cancelled", finished_at=_now())
    except Exception as e:  # noqa: BLE001
        repo.update(exp_id, status="failed", error=f"{type(e).__name__}: {e}", finished_at=_now())
        raise
    finally:
        if exp["cvm_id"]:
            vms.release_cvm(exp["cvm_id"])


def _maybe_promote_model(plant, best, theta, exp):
    """Associe la loi au plant si elle est meilleure que son modèle actuel."""
    current = plants_repo.get(plant["id"])
    if current["learning_model"]:
        dyn = plant_services.build_dynamics(current)
        old = Node.from_dict(json.loads(current["learning_model"]))
        a, s = dyn.simulate(old.compile(), current["reference"], current["steps"], current["dt"], 0.0)
        old_theta = evaluate_cost(exp["cost_fn"], a, s, current["reference"], exp["epsilon"], current["dt"])[0] \
            if len(a) == current["steps"] else float("inf")
        if old_theta <= theta:
            return
    plants_repo.set_learning_model(plant["id"], best.to_dict(), f"GP — expérience #{exp['id']} (θ={theta:.4g})")


def _now():
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
