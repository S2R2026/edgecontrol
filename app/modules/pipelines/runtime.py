"""Exécution d'un pipeline (thread de fond).

    définition ──seed──► plan initial ──► étapes dans l'ordre (les agents modifient le plan,
    les étapes d'exécution le lisent) ──► résultats, meilleure loi, signature ──► CVM libérée
"""
import hashlib
import json
from datetime import datetime, timezone

from app.modules.agents.context import AgentContext
from app.modules.algorithms import AlgorithmTask, build_algorithm
from app.modules.checkpoint import CheckpointedExecutor, CheckpointParams
from app.modules.control_law import Node, ParseError, parse
from app.modules.cost import evaluate_cost
from app.modules.llm import services as llm_services
from app.modules.plants import repository as plants_repo
from app.modules.plants import services as plant_services
from app.modules.vms import services as vms
from . import repository as repo
from .stages import STAGES, StageError


class Cancelled(Exception):
    pass


def _now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


class PipelineRuntime:
    def __init__(self, run):
        self.run = run
        self.run_id = run["id"]
        self.definition = json.loads(run["definition"])
        self.plant = plants_repo.get(run["plant_id"])
        self.stage_index = None
        self.stage_state = json.loads(run["stages_state"])
        self.ctx = AgentContext(self.plant, run["owner_id"], log=self.emit)
        for s in self.definition["stages"]:
            STAGES.get(s["type"]).seed(self.ctx.plan, s["config"])
        self.cvm = None
        self.analysis = None
        self.use_plant_model = True
        self.llm_config_id = None
        self._llm = None

    # ---------------------------------------------------------------- journal
    def emit(self, kind, payload):
        repo.add_event(self.run_id, self.stage_index, kind, payload)

    def set_stage(self, i, status, summary=None):
        self.stage_state[i]["status"] = status
        if summary is not None:
            self.stage_state[i]["summary"] = summary
        repo.update_run(self.run_id, stages_state=self.stage_state)

    def save_plan(self):
        repo.update_run(self.run_id, plan=self.ctx.plan)

    def check_cancel(self):
        if repo.run_status(self.run_id) == "cancelling":
            raise Cancelled()

    # ---------------------------------------------------------------- CVM
    def ensure_cvm(self):
        if self.cvm is not None:
            return self.cvm
        holder = next((c for c in vms.list_cvms() if c["plant_id"] == self.plant["id"]), None)
        if holder is not None:
            raise StageError(f"Ce plant est déjà servi par {holder['name']} (une autre exécution est en cours)")
        vm = self.ctx.plan["vm"]
        free = [c for c in vms.list_cvms() if c["status"] == "free"]
        if not free:
            raise StageError("Aucune CVM libre")
        if vm["policy"] == "specific" and vm.get("cvm_id"):
            pick = next((c for c in free if c["id"] == vm["cvm_id"]), None)
            if pick is None:
                raise StageError("La CVM demandée n'est pas libre")
        elif vm["policy"] == "plant_edge":
            local = [c for c in free if c["edge_id"] == self.plant["edge_id"]]
            pick = max(local or free, key=lambda c: c["mips"])
        elif vm["policy"] == "least_failures":
            pick = min(free, key=lambda c: (c["failures"], -c["mips"]))
        else:
            pick = max(free, key=lambda c: c["mips"])
        self.cvm = vms.allocate_cvm(self.plant["id"], preferred_id=pick["id"])
        if self.cvm is None:
            raise StageError("La CVM vient d'être prise par un autre utilisateur, relancez")
        repo.update_run(self.run_id, cvm_id=self.cvm["id"])
        self.emit("vm", {"cvm": self.cvm["name"], "mips": self.cvm["mips"], "policy": vm["policy"]})
        return self.cvm

    # ---------------------------------------------------------------- algorithmes
    def _seeds(self):
        seeds = []
        if self.use_plant_model:
            current = plants_repo.get(self.plant["id"])
            if current["learning_model"]:
                seeds.append(Node.from_dict(json.loads(current["learning_model"])))
        for expr in self.ctx.plan.get("seeds", []):
            try:
                seeds.append(parse(expr))
            except ParseError as e:
                self.emit("log", {"message": f"Graine ignorée ({expr}) : {e}"})
        return seeds

    def _llm_client(self):
        if self._llm is None:
            self._llm = llm_services.get_client(self.llm_config_id, self.run["owner_id"], purpose="llm_search")
        return self._llm

    def run_algorithm(self, name, params, tag=None):
        self.check_cancel()
        n = sum(1 for r in self.ctx.results if r["algorithm"] == name) + 1
        label = name if n == 1 else f"{name}#{n}"
        plan = self.ctx.plan
        context = {"plant_summary": self.analysis or {}, "plant": self.plant,
                   "log": lambda k, m: self.emit("log", {"message": m})}
        if name == "llm_search":
            context["llm"] = self._llm_client()
        if self.analysis is None:
            self.analysis = plant_services.analyze(self.plant)
            context["plant_summary"] = self.analysis
        # Compteur externe à l’état checkpointé : inclut les évaluations refaites après panne.
        raw_evaluator = plant_services.make_evaluator(self.plant, plan["cost_fn"], plan["epsilon"])
        evaluation_counter = {"total": 0}

        def counted_evaluator(tree, seed):
            evaluation_counter["total"] += 1
            return raw_evaluator(tree, seed)

        algo = build_algorithm(name, params, counted_evaluator,
                               plant_services.build_dynamics(self.plant).state_dim, self._seeds(), context,
                               owner_id=self.run["owner_id"])
        unit_time = vms.execution_time(plan["task_length"], self.cvm["mips"]) / algo.max_units()   # éq. (1)
        ck = plan["checkpoint"]
        cp = CheckpointParams(unit_time=unit_time, interval=ck["interval"], phi_c=ck["phi_c"], eta=ck["eta"],
                              p_rollback=ck["p_rollback"], rollback_cost=ck["rollback_cost"],
                              restart_cost=ck["restart_cost"], enabled=ck["enabled"],
                              seed=int(ck.get("failure_seed", 7)) + len(self.ctx.results))
        ref = f"pipeline_run:{self.run_id}:{label}"
        self.emit("algo_start", {"label": label, "algorithm": name, "params": algo.cfg, "tag": tag,
                                 "unit_time": unit_time, "seeds": len(algo.seed_trees)})

        def on_event(kind, t, info):
            self.emit("checkpoint_event", {"label": label, "event": kind, "t": round(t, 3), **info})
            if kind == "failure":
                vms.mark_failure(self.cvm["id"])

        def on_cancel():
            return repo.run_status(self.run_id) == "cancelling"

        task = AlgorithmTask(
            algo,
            on_unit=lambda e: self.emit("algo_unit", {"label": label, **e}),
            on_restore=lambda gen: self.emit("algo_restore", {"label": label, "generation": gen}),
            should_cancel=on_cancel,
        )
        executor = CheckpointedExecutor(
            cp,
            save=lambda snap: (vms.store("checkpoint", ref, snap), vms.purge("checkpoint", ref, keep_last=2)),
            load=lambda: vms.load_latest("checkpoint", ref),
            on_event=on_event,
        )
        try:
            stats = executor.run(task)
        except AlgorithmTask.Cancelled:
            raise Cancelled()
        finally:
            vms.purge("checkpoint", ref)
        stats["evaluations_total"] = evaluation_counter["total"]
        stats["evaluations_recomputed"] = max(0, evaluation_counter["total"] - algo.evaluations)
        stats["failure_seed"] = cp.seed
        result = {"label": label, "algorithm": name, "cost": algo.best_cost, "law": algo.best.to_dict(),
                  "law_str": str(algo.best), "iterations": algo.generation, "stop_reason": algo.stop_reason,
                  "evaluations": algo.evaluations, "stats": stats, "tag": tag,
                  "history": [{"generation": h["generation"], "best": h["best"], "mean": h["mean"]} for h in algo.history]}
        self.ctx.results.append(result)
        repo.update_run(self.run_id, results=self.ctx.results)
        self.emit("algo_done", {k: v for k, v in result.items() if k != "history"})
        return result

    # ---------------------------------------------------------------- déploiement
    def deploy(self, cfg):
        if not self.ctx.results:
            raise StageError("Aucun résultat à déployer")
        best = min(self.ctx.results, key=lambda r: r["cost"])
        tree = Node.from_dict(best["law"])
        d = plant_services.build_dynamics(self.plant)
        sim = d.run_scenario(tree.compile(), self.plant["steps"], self.plant["dt"], reference=self.plant["reference"])
        theta, th_a, th_s = evaluate_cost(self.ctx.plan["cost_fn"], sim["alpha"], sim["sigma"],
                                          self.plant["reference"], self.ctx.plan["epsilon"], self.plant["dt"])
        law_json = json.dumps(best["law"])
        signature = vms.sign_command(self.plant["idp"], hashlib.sha256(law_json.encode()).digest()) if cfg["sign"] else None
        promoted = False
        if cfg["promote"] != "never":
            current = plants_repo.get(self.plant["id"])
            better = True
            if cfg["promote"] == "if_better" and current["learning_model"]:
                old = Node.from_dict(json.loads(current["learning_model"]))
                o = d.run_scenario(old.compile(), self.plant["steps"], self.plant["dt"], reference=self.plant["reference"])
                old_theta = 1e6 if o["diverged"] else evaluate_cost(self.ctx.plan["cost_fn"], o["alpha"], o["sigma"],
                                                                    self.plant["reference"], self.ctx.plan["epsilon"],
                                                                    self.plant["dt"])[0]
                better = theta < old_theta
            if better:
                plants_repo.set_learning_model(self.plant["id"], best["law"],
                                               f"Pipeline — exécution #{self.run_id}, {best['label']} (θ={theta:.4g})")
                vms.store("model", f"plant:{self.plant['idp']}", {"law": best["law"], "cost": theta, "pipeline_run": self.run_id})
                promoted = True
        info = {"label": best["label"], "algorithm": best["algorithm"], "cost": best["cost"], "theta_noiseless": theta,
                "theta_alpha": th_a, "theta_sigma": th_s, "law": best["law"], "law_str": best["law_str"],
                "promoted": promoted, "trajectory": {"alpha": [a[0] for a in sim["alpha"]], "sigma": sim["sigma"]}}
        repo.update_run(self.run_id, best=info, signature=signature)
        self.emit("deploy", {k: v for k, v in info.items() if k != "trajectory"})
        return f"{best['label']} θ = {theta:.4g}" + (" · associée au plant" if promoted else "") + (" · signée" if signature else "")

    # ---------------------------------------------------------------- boucle
    def execute(self):
        repo.update_run(self.run_id, status="running")
        self.save_plan()
        try:
            for i, s in enumerate(self.definition["stages"]):
                self.check_cancel()
                self.stage_index = i
                self.set_stage(i, "running")
                self.emit("stage_start", {"type": s["type"], "label": STAGES.get(s["type"]).label})
                summary = STAGES.get(s["type"]).run(self, s["config"])
                self.set_stage(i, "done", summary)
                self.emit("stage_done", {"type": s["type"], "summary": summary})
            if not any(s["type"] == "deploy" for s in self.definition["stages"]) and self.ctx.results:
                best = min(self.ctx.results, key=lambda r: r["cost"])
                repo.update_run(self.run_id, best={k: v for k, v in best.items() if k != "history"})
            repo.update_run(self.run_id, status="done", plan=self.ctx.plan, finished_at=_now())
        except Cancelled:
            self._fail_stage("cancelled", "annulé")
        except Exception as e:  # noqa: BLE001
            self._fail_stage("failed", f"{type(e).__name__}: {e}")
            if not isinstance(e, StageError):
                raise
        finally:
            if self.cvm is not None:
                vms.release_cvm(self.cvm["id"])

    def _fail_stage(self, status, message):
        if self.stage_index is not None:
            self.set_stage(self.stage_index, "failed" if status == "failed" else "cancelled", message)
        for j in range((self.stage_index or 0) + 1, len(self.stage_state)):
            self.stage_state[j]["status"] = "skipped"
        repo.update_run(self.run_id, status=status, stages_state=self.stage_state, error=message, finished_at=_now())
        self.emit("error" if status == "failed" else "log", {"message": message})


def run_pipeline(run_id):
    PipelineRuntime(repo.get_run(run_id)).execute()
