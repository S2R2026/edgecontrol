"""Exécution des variantes de GP pour la campagne « GP et ses variantes » (voir catalog.py).

Variantes (app/modules/gp/hybrid.py) : GP standard de l'article (inchangé) et ses enrichissements
M (métaheuristique DE sur les constantes : GP mémétique), R (sélection des opérateurs par apprentissage
par renforcement) et C (initialisation à base de cas, CBL), seuls ou combinés.

Conventions de toute la campagne :
- graine GP du run r : 43 + r (graine de l'article pour r = 0) ; graine des pannes : 7 + r ;
- toutes les variantes d'un même run partagent la graine : comparaisons appariées ;
- base de cas : construite par A-03 (plants historiques du même type, paramètres tirés à ±50 %),
  stockée comme dans une SVM (JSON) dans resultats_tests/A-03/casebase.json ;
- coût d'une évaluation de θ : 25 MI sur une CVM de 2 000 MIPS = 0,0125 s (TIME_PER_EVAL) ; la durée
  simulée d'une génération est proportionnelle aux évaluations qu'elle a réellement coûtées.
"""
import math
import random
import time

from app.modules.checkpoint.executor import CheckpointedExecutor, CheckpointParams
from app.modules.control_law import Node, terminals_for
from app.modules.cost import evaluate_cost
from app.modules.gp import CaseBase, GPConfig, HybridConfig, make_engine
from app.modules.plants import dynamics as dyn

from .common import PLANT, GPUnitTask, read_json, results_dir

ORDER = ["standard", "memetic", "rl", "cbl", "memetic_rl", "memetic_cbl", "cbl_rl", "hybrid"]
SHORT = {"standard": "GP", "memetic": "GP-M", "rl": "GP-R", "cbl": "GP-C", "memetic_rl": "GP-MR",
         "memetic_cbl": "GP-MC", "cbl_rl": "GP-CR", "hybrid": "GP-MCR"}
SINGLE = ["standard", "memetic", "rl", "cbl"]
GP_SEED0, FAIL_SEED0 = 43, 7
TIME_PER_EVAL = 25.0 / 2000.0            # s par évaluation de θ (25 MI sur 2 000 MIPS)
NOMINAL = ("mass_spring", dict(PLANT["params"]))


# ---------------------------------------------------------------------------- plants et évaluateur
def plant_eval(kind, params=None, delay_ms=0):
    """(dynamique, évaluateur θ(tree, seed)) d'un procédé quelconque, protocole de l'article (10 s, pas 0,05 s)."""
    d = dyn.build(kind, dict(params) if params else None)
    if delay_ms:
        d.delay_steps = int(round(delay_ms / 1000 / PLANT["dt"]))

    def ev(tree, seed=0):
        try:
            a, s = d.simulate(tree.compile(), PLANT["reference"], PLANT["steps"], PLANT["dt"], 0.0, random.Random(seed))
        except (OverflowError, ValueError, ZeroDivisionError):
            return 1e6
        if len(a) < PLANT["steps"]:
            return 1e6
        return evaluate_cost(PLANT["cost_fn"], a, s, PLANT["reference"], PLANT["epsilon"], PLANT["dt"])[0]
    return d, ev


class Counter:
    """Compte toutes les évaluations, y compris celles refaites après une panne (non restauré)."""

    def __init__(self, ev):
        self.ev, self.total = ev, 0

    def __call__(self, tree, seed):
        self.total += 1
        return self.ev(tree, seed)


# ---------------------------------------------------------------------------- base de cas
def load_casebase():
    p = results_dir("A-03") / "casebase.json"
    return CaseBase.from_json(p.read_text(encoding="utf-8")) if p.exists() else CaseBase()


def historical_plants(n, seed=2024):
    """n plants historiques du type masse-ressort : m, k, c tirés log-uniformément à ×/÷ 1,5 du nominal,
    hors d'un voisinage de 5 % du procédé nominal (la base ne contient jamais le procédé à commander)."""
    rng = random.Random(seed)
    out = []
    while len(out) < n:
        p = {k: v * math.exp(rng.uniform(-math.log(1.5), math.log(1.5))) for k, v in PLANT["params"].items()}
        if max(abs(math.log(p[k] / PLANT["params"][k])) for k in p) > 0.05:
            out.append({k: round(v, 4) for k, v in p.items()})
    return out


# ---------------------------------------------------------------------------- loi : complexité
def law_size(tree):
    nodes = list(tree.walk())
    return {"size": len(nodes), "depth": max(lv for *_, lv in nodes),
            "constants": sum(1 for n, *_ in nodes if n.op == "const")}


# ---------------------------------------------------------------------------- exécution d'une variante
def gp_cfg(profile, seed, budget=None, **over):
    cfg = {"pop_size": profile["v_pop"], "max_generations": profile["v_generations"], "seed": seed}
    if budget:                                         # budget d'évaluations : seul critère d'arrêt
        cfg.update(max_generations=1000, stagnation_generations=10 ** 6)
    cfg.update(over)
    return GPConfig.from_dict(cfg)


def build(variant, profile, seed, kind="mass_spring", params=None, casebase=None, budget=None, hp=None,
          extra_seeds=(), gp_over=None, pid_terms=False):
    """Construit le moteur de la variante pour un procédé ; retourne (engine, compteur, infos CBL)."""
    params = dict(params if params is not None else PLANT["params"])
    d, ev = plant_eval(kind, params)
    cnt = Counter(ev)
    hp = dict(hp or {})
    hc = HybridConfig.from_variant(variant, **hp)
    seeds, info = list(extra_seeds), []
    if hc.cbl and casebase is not None and len(casebase):
        n_max = max(1, int(round(hc.cbl_fraction * profile["v_pop"])))
        trees, info = casebase.seeds(kind, params, k=hc.cbl_k, n_max=n_max)
        seeds += trees
    eng = make_engine(gp_cfg(profile, seed, budget, **(gp_over or {})), cnt, terminals_for(d.state_dim, pid_terms),
                      seed_trees=seeds, variant=variant, **hp)
    return eng, cnt, info


def finish(variant, eng, cnt, info, wall, curve=None, stats=None):
    s = eng.summary() if hasattr(eng, "summary") else {"variant": "standard"}
    res = {"variant": variant, "label": SHORT.get(variant, variant), "theta": eng.best_cost,
           "law": eng.best.to_dict(), "law_text": str(eng.best), "generations": eng.generation,
           "stop_reason": eng.stop_reason, "evaluations": eng.evaluations, "evaluations_total": cnt.total,
           "evaluations_recomputed": max(0, cnt.total - eng.evaluations), "wall_s": wall,
           "cases_used": len(info), "case_distance": info[0]["distance"] if info else None,
           "local_search_evaluations": s.get("local_search_evaluations", 0),
           "actions": s.get("actions"), **law_size(eng.best)}
    if curve is not None:
        res["curve"] = curve
    if stats is not None:
        res["stats"] = stats
    return res


def run(variant, profile, seed, kind="mass_spring", params=None, casebase=None, budget=None, hp=None,
        extra_seeds=(), gp_over=None, target=None):
    """Exécute la variante sans panne. budget = nombre d'évaluations (arrêt par stagnation désactivé).
    curve = [(évaluations, meilleur θ)] après chaque génération ; evals_to_target si target est donné."""
    eng, cnt, info = build(variant, profile, seed, kind, params, casebase, budget, hp, extra_seeds, gp_over)
    t0 = time.perf_counter()
    eng.initialize()
    curve = [(eng.evaluations, eng.best_cost)]
    while not eng.done and (budget is None or eng.evaluations < budget):
        eng.step()
        curve.append((eng.evaluations, eng.best_cost))
    res = finish(variant, eng, cnt, info, time.perf_counter() - t0, curve)
    if target is not None:
        res["evals_to_target"] = next((e for e, c in curve if c <= target), None)
    return res


def ck_params(strategy, fail_seed, eta=0.05, p_rollback=0.9, phi_c=0.5, rollback_cost=0.5, restart_cost=2.0):
    """Stratégies : « aucun » (une panne relance tout), « young » (intervalle √(2φc/η)),
    « génération » (une sauvegarde par génération). Durée d'une unité = évaluations × TIME_PER_EVAL."""
    p = CheckpointParams(unit_time=1.0, interval=0.0, phi_c=phi_c, eta=eta, p_rollback=p_rollback,
                         rollback_cost=rollback_cost, restart_cost=restart_cost, enabled=True, seed=fail_seed,
                         max_failures=5000, time_per_eval=TIME_PER_EVAL)
    if strategy == "aucun" or (strategy == "young" and eta <= 0):
        p.enabled = False
    elif strategy == "génération":
        p.interval = 1e-9
    return p


def run_checkpointed(variant, profile, seed, params, casebase=None, kind="mass_spring", plant_params=None,
                     budget=None):
    """Exécute la variante sous l'exécuteur checkpointé (pannes de CVM, sauvegardes en SVM)."""
    eng, cnt, info = build(variant, profile, seed, kind, plant_params, casebase, budget)
    t0 = time.perf_counter()
    stats = CheckpointedExecutor(params).run(GPUnitTask(eng, variable_time=True))
    return finish(variant, eng, cnt, info, time.perf_counter() - t0, stats=stats)


def law_from(d):
    return Node.from_dict(d)


# ---------------------------------------------------------------------------- statistiques non paramétriques
def wilcoxon(x, y):
    """Test des rangs signés de Wilcoxon apparié (bilatéral, approximation normale avec correction des
    ex æquo) : retourne (W, p). Différences nulles écartées."""
    d = [a - b for a, b in zip(x, y) if a is not None and b is not None and a - b != 0]
    n = len(d)
    if n == 0:
        return 0.0, 1.0
    order = sorted(range(n), key=lambda i: abs(d[i]))
    ranks = [0.0] * n
    i = 0
    ties = 0.0
    while i < n:
        j = i
        while j + 1 < n and abs(d[order[j + 1]]) == abs(d[order[i]]):
            j += 1
        r = (i + j) / 2 + 1
        for k in range(i, j + 1):
            ranks[order[k]] = r
        t = j - i + 1
        ties += t ** 3 - t
        i = j + 1
    w_plus = sum(r for r, v in zip(ranks, d) if v > 0)
    mu = n * (n + 1) / 4
    sd = math.sqrt(n * (n + 1) * (2 * n + 1) / 24 - ties / 48)
    if sd == 0:
        return w_plus, 1.0
    z = (w_plus - mu - math.copysign(0.5, w_plus - mu)) / sd if w_plus != mu else 0.0
    p = math.erfc(abs(z) / math.sqrt(2))
    return w_plus, min(1.0, p)


def holm(pvals):
    """Correction de Holm-Bonferroni : {clé: p ajusté}."""
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m, out, run_max = len(items), {}, 0.0
    for i, (k, p) in enumerate(items):
        run_max = max(run_max, min(1.0, (m - i) * p))
        out[k] = run_max
    return out


def cliffs_delta(x, y):
    """δ de Cliff : P(x < y) − P(x > y) ; > 0 signifie x plus petit (meilleur pour un coût)."""
    x = [a for a in x if a is not None]
    y = [b for b in y if b is not None]
    if not x or not y:
        return None
    lt = sum(1 for a in x for b in y if a < b)
    gt = sum(1 for a in x for b in y if a > b)
    return (lt - gt) / (len(x) * len(y))


def median(v):
    v = sorted(a for a in v if a is not None)
    if not v:
        return None
    n = len(v)
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2


def quantile(v, q):
    v = sorted(a for a in v if a is not None)
    if not v:
        return None
    return v[min(len(v) - 1, int(round(q * (len(v) - 1))))]
