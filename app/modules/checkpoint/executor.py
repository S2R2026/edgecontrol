"""Algorithme 3 — exécution checkpointée d'une tâche de commande sur une CVM.

    WHILE la tâche n'est pas terminée
        exécuter une unité de travail (durée φ_unit = lg_unit / mips)
        IF panne de la CVM pendant l'unité (ou pendant la sauvegarde)
            avec probabilité p : rollback (durée ε) vers le dernier état sauvegardé
            sinon             : restart (durée δ) de la tâche depuis le début
        ELSE IF intervalle I écoulé ET travail restant > φc
            SaveVMState → SVM (durée φc)
    (sauvegarde finale facultative, désactivée par défaut : final_checkpoint)

L'horloge est simulée (les pannes ne sont pas réelles) : on rejoue fidèlement
le comportement du système, et le travail perdu est réellement recalculé.

Une « tâche » doit fournir :
    task.done -> bool ; task.step() ; task.snapshot() -> dict ; task.restore(dict)
    task.reset()  (repartir de zéro) ; task.remaining_units() -> int (estimation)
"""
import math
import random
from dataclasses import asdict, dataclass

from . import model


@dataclass
class CheckpointParams:
    unit_time: float = 1.0       # φ d'une unité de travail (s)
    interval: float = 0.0        # I ; 0 → intervalle optimal de Young (éq. 11)
    phi_c: float = 0.5           # coût d'une sauvegarde (s)
    eta: float = 0.02            # taux de panne (1/s)
    p_rollback: float = 0.9      # p
    rollback_cost: float = 0.5   # ε
    restart_cost: float = 2.0    # δ
    enabled: bool = True         # False → aucun checkpoint (comparaison)
    seed: int = 7
    max_failures: int = 500
    # Sauvegarde après la fin de la tâche. Désactivée par défaut : une tâche terminée n'a plus
    # rien à protéger, et les résultats publiés (calculateur, Tables 7-11) ne la comptent pas.
    # Mettre True pour reproduire l'ancien comportement des expériences et pipelines.
    final_checkpoint: bool = False
    # Forme de la loi des pannes : 1 → exponentielle (hypothèse de Young) ; Weibull sinon, de même
    # moyenne 1/η. k < 1 : pannes groupées (mortalité précoce) ; k > 1 : pannes d'usure.
    weibull_shape: float = 1.0
    # Durée d'une unité proportionnelle au calcul réellement effectué : si > 0 et si la tâche expose
    # last_unit_evaluations, une unité dure (évaluations de l'unité) × time_per_eval au lieu de
    # unit_time. Utile quand les unités n'ont pas toutes le même coût (variantes de GP avec
    # recherche locale). 0 → durée fixe unit_time (comportement d'origine).
    time_per_eval: float = 0.0

    def effective_interval(self):
        if self.interval and self.interval > 0:
            return self.interval
        if self.eta <= 0:
            return float("inf")
        return model.optimal_interval(1.0 / self.eta, self.phi_c)

    def to_dict(self):
        return asdict(self)


class CheckpointedExecutor:
    def __init__(self, params: CheckpointParams, save=None, load=None, on_event=None):
        """save(snapshot) / load() -> snapshot : stockage SVM ; on_event(kind, t, info)."""
        self.p = params
        self.rng = random.Random(params.seed)
        self._mem = None
        self.save = save or self._mem_save
        self.load = load or (lambda: self._mem)
        self.on_event = on_event or (lambda *a: None)
        self.stats = {"sim_time": 0.0, "useful_time": 0.0, "lost_time": 0.0, "checkpoint_time": 0.0,
                      "recovery_time": 0.0, "checkpoints": 0, "failures": 0, "rollbacks": 0,
                      "restarts": 0, "interval": params.effective_interval(),
                      # pannes survenues pendant une sauvegarde (le checkpoint en cours est perdu)
                      "save_failures": 0,
                      # restaurations tentées depuis un checkpoint valide mais échouées (proba 1 − p)
                      "restore_failures": 0}

    def _mem_save(self, snap):
        self._mem = snap

    def _next_failure(self, t):
        if self.p.eta <= 0:
            return math.inf
        k = getattr(self.p, "weibull_shape", 1.0) or 1.0
        if k == 1.0:  # même tirage qu'avant : les résultats exponentiels restent identiques
            return t + self.rng.expovariate(self.p.eta)
        scale = (1.0 / self.p.eta) / math.gamma(1.0 + 1.0 / k)  # moyenne = 1/η
        return t + self.rng.weibullvariate(scale, k)

    def _checkpoint(self, task, t):
        self.save(task.snapshot())
        self.ckpt_units = self.progress
        self.stats["checkpoints"] += 1
        self.stats["checkpoint_time"] += self.p.phi_c
        self.on_event("checkpoint", t + self.p.phi_c, {"units": self.progress})
        return t + self.p.phi_c

    def run(self, task):
        s, prm = self.stats, self.p
        interval = s["interval"]
        t, since = 0.0, 0.0
        self.initial = task.snapshot()
        self.progress, self.ckpt_units = 0, None   # unités faites / unités au dernier checkpoint
        next_fail = self._next_failure(t)

        variable = prm.time_per_eval > 0 and hasattr(task, "last_unit_evaluations")
        s["useful_time"] = 0.0
        done_time = []                       # durée de chaque unité de la progression courante
        while not task.done:
            if s["failures"] >= prm.max_failures:
                raise RuntimeError(f"Trop de pannes ({s['failures']}) : la tâche ne progresse pas "
                                   f"(η trop élevé ou unité de travail trop longue).")
            if variable:
                # l'unité est calculée, puis sa durée est connue ; une panne pendant l'unité
                # annule son résultat (restauration du checkpoint ou de l'état initial)
                task.step()
                d = task.last_unit_evaluations * prm.time_per_eval
                if t + d > next_fail:
                    t = self._fail(task, next_fail, partial_work=next_fail - t)
                    done_time = done_time[: self.progress]
                    self._durations = done_time
                    since, next_fail = 0.0, self._next_failure(t)
                    continue
            else:
                d = prm.unit_time
                # ---- panne pendant l'unité de travail ?
                if t + d > next_fail:
                    t = self._fail(task, next_fail, partial_work=next_fail - t)
                    since, next_fail = 0.0, self._next_failure(t)
                    continue
                task.step()
            self.progress += 1
            done_time = done_time[: self.progress - 1] + [d]
            self._durations = done_time
            t += d
            since += d

            # ---- sauvegarde ?
            avg = (sum(done_time) / len(done_time)) if (variable and done_time) else prm.unit_time
            remaining = task.remaining_units() * avg
            if prm.enabled and not task.done and since >= interval \
                    and model.should_checkpoint(remaining, prm.phi_c, avg):
                if t + prm.phi_c > next_fail:  # panne pendant la sauvegarde : elle est perdue
                    s["save_failures"] += 1
                    t = self._fail(task, next_fail, partial_checkpoint=next_fail - t)
                    since, next_fail = 0.0, self._next_failure(t)
                    continue
                t = self._checkpoint(task, t)
                since = 0.0

        # La sauvegarde finale n'est pas nécessaire pour une tâche terminée.
        # Elle peut être activée explicitement pour les anciens workflows.
        if prm.enabled and getattr(prm, "final_checkpoint", False):
            t = self._checkpoint(task, t)
        s["sim_time"] = t
        s["useful_time"] = sum(done_time) if variable else self.progress * prm.unit_time
        return s

    def _fail(self, task, t_fail, partial_work=0.0, partial_checkpoint=0.0):
        s, prm = self.stats, self.p
        s["failures"] += 1
        has_checkpoint = prm.enabled and self.ckpt_units is not None
        durs = getattr(self, "_durations", None) if prm.time_per_eval > 0 else None

        def work(a, b):                      # temps des unités a..b-1 (exact si durées mesurées)
            return sum(durs[a:b]) if durs is not None else (b - a) * prm.unit_time
        if has_checkpoint and self.rng.random() < prm.p_rollback:
            lost = work(self.ckpt_units, self.progress) + partial_work
            task.restore(self.load())
            self.progress = self.ckpt_units
            kind, cost = "rollback", prm.rollback_cost
            s["rollbacks"] += 1
        else:
            # restart : la tâche reprend du début ; tout le travail effectué est perdu
            if has_checkpoint:
                s["restore_failures"] += 1
            lost = work(0, self.progress) + partial_work
            task.restore(self.initial)
            self.progress, self.ckpt_units = 0, None
            kind, cost = "restart", prm.restart_cost
            s["restarts"] += 1
        # Le temps passé dans une sauvegarde interrompue est également perdu.
        s["lost_time"] += lost + partial_checkpoint
        s["recovery_time"] += cost
        self.on_event("failure", t_fail, {"lost": round(lost, 4)})
        self.on_event(kind, t_fail + cost, {"units": self.progress})
        return t_fail + cost
