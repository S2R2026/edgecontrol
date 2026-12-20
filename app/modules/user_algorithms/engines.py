"""Implémentations Algorithm des algorithmes personnalisés.

Chaque algorithme utilisateur devient une sous-classe créée à la volée (services.make_class)
de TemplateAlgorithm ou AskTellAlgorithm, portant sa spécification en attribut de classe.
"""
from app.modules.algorithms.base import COMMON_STOP, Algorithm, Param
from app.modules.control_law import ParseError, parse, pid_tree, random_tree, to_expression
from app.modules.gp import operators as gp_ops
from . import protocol


# ============================================================================ modèle paramétrique
def render_template(template, names, values):
    text = template
    for n, v in zip(names, values):
        text = text.replace("{" + n + "}", f"({v:.6g})")
    return text


class TemplateAlgorithm(Algorithm):
    """Optimise les paramètres d'une famille de lois par évolution différentielle."""
    family = "personnalisé"
    spec = {}
    params = [
        Param("pop_size", "int", 20, 6, 300),
        Param("iterations", "int", 30, 1, 1000),
        Param("F", "float", 0.7, 0.1, 2.0, help="facteur de mutation différentielle"),
        Param("CR", "float", 0.9, 0, 1, help="taux de croisement"),
    ] + COMMON_STOP

    def _names(self):
        return [p["name"] for p in self.spec["params"]]

    def _bounds(self):
        return [(float(p["min"]), float(p["max"])) for p in self.spec["params"]]

    def _tree(self, x):
        return parse(render_template(self.spec["template"], self._names(), x))

    def _cost(self, x):
        try:
            return self.evaluate(self._tree(x))
        except ParseError:
            return 1e6

    def _clip(self, x):
        return [min(max(v, lo), hi) for v, (lo, hi) in zip(x, self._bounds())]

    def _publish(self):
        i = min(range(len(self.costs)), key=lambda j: self.costs[j])
        return self.record(self.costs, self._tree(self.pop[i]) if self.costs[i] <= self.best_cost else None)

    def initialize(self):
        n = self.cfg["pop_size"]
        init = [p.get("init") for p in self.spec["params"]]
        self.pop = []
        if all(v is not None for v in init):
            self.pop.append(self._clip([float(v) for v in init]))
        while len(self.pop) < n:
            self.pop.append([self.rng.uniform(lo, hi) for lo, hi in self._bounds()])
        self.costs = [self._cost(x) for x in self.pop]
        self._publish()

    def step(self):
        n, F, CR, d = len(self.pop), self.cfg["F"], self.cfg["CR"], len(self._bounds())
        for i in range(n):
            a, b, c = self.rng.sample([j for j in range(n) if j != i], 3)
            jr = self.rng.randrange(d)
            trial = self._clip([self.pop[a][k] + F * (self.pop[b][k] - self.pop[c][k])
                                if (self.rng.random() < CR or k == jr) else self.pop[i][k] for k in range(d)])
            ct = self._cost(trial)
            if ct <= self.costs[i]:
                self.pop[i], self.costs[i] = trial, ct
        self._publish()

    def state(self):
        return {"pop": self.pop, "costs": self.costs}

    def load_state(self, s):
        self.pop, self.costs = s["pop"], s["costs"]


# ============================================================================ API externe / script
class AskTellAlgorithm(Algorithm):
    """Demande des lois à un service externe (protocole edge-algo/1), les évalue et les classe."""
    family = "personnalisé"
    spec = {}
    kind = "external_api"
    token = None
    code = None
    allow_private = False
    params = [
        Param("iterations", "int", 10, 1, 500),
        Param("candidates", "int", 6, 1, 50, help="lois demandées par itération"),
        Param("keep", "int", 8, 2, 50, help="meilleures lois renvoyées à l'algorithme"),
        Param("timeout_s", "int", 10, 1, 120, help="délai maximal d'un appel"),
    ] + COMMON_STOP

    def _log(self, msg):
        if self.context.get("log"):
            self.context["log"]("user_algo", msg)

    def _request(self):
        return {
            "protocol": protocol.PROTOCOL, "action": "propose", "iteration": self.generation,
            "n": self.cfg["candidates"], "variables": self.variables + ["ie", "de"],
            "functions": ["sin", "cos", "exp", "log", "tan"],
            "plant": self.context.get("plant_summary", {}),
            "history": [{"expr": to_expression(t), "cost": round(c, 8)} for t, c in self.elite],
            "params": self.spec.get("static_params", {}), "state": self.remote_state,
        }

    def _call(self, req):
        if self.kind == "python":
            return protocol.call_python(self.code, req, timeout=self.cfg["timeout_s"])
        return protocol.call_http(self.spec["url"], req, token=self.token, timeout=self.cfg["timeout_s"],
                                  allow_private=self.allow_private)

    def _ask(self):
        laws, rejected = [], 0
        try:
            resp = self._call(self._request())
            self.remote_state = resp["state"]
            self.errors = 0
            for text in resp["laws"]:
                try:
                    laws.append(parse(text))
                except ParseError as e:
                    rejected += 1
                    self._log(f"loi refusée « {text[:80]} » : {e}")
            if resp["done"]:
                self.remote_done = True
        except protocol.ProtocolError as e:
            self.errors += 1
            self._log(f"appel en échec ({self.errors}) : {e}")
        self.rejected += rejected
        vars_ = self.variables + ["ie", "de"]
        target = 0 if laws else self.cfg["candidates"]       # aucune loi exploitable → repli : mutations
        while len(laws) < target:
            base = self.rng.choice(self.elite)[0] if self.elite else random_tree(self.rng, vars_, 3)
            laws.append(gp_ops.mutate(base, self.rng, vars_, 7))
        return laws

    def _merge(self, trees):
        scored = self.elite + [(t, self.evaluate(t)) for t in trees]
        seen, out = set(), []
        for t, c in sorted(scored, key=lambda x: x[1]):
            if t.key() not in seen:
                seen.add(t.key())
                out.append((t, c))
        self.elite = out[: self.cfg["keep"]]
        entry = self.record([c for _, c in scored], self.elite[0][0] if self.elite[0][1] <= self.best_cost else None)
        if self.remote_done and not self.stop_reason:
            self.stop_reason = "arrêt demandé par l'algorithme externe"
        if self.errors >= 3 and not self.stop_reason:
            self.stop_reason = "trois appels en échec consécutifs"
        return entry

    def initialize(self):
        self.elite, self.remote_state, self.remote_done, self.errors, self.rejected = [], None, False, 0, 0
        seeds = list(self.seed_trees) or [pid_tree(1.0, 0.1, 0.05)]
        self.elite = sorted(((t, self.evaluate(t)) for t in seeds), key=lambda x: x[1])
        self._merge(self._ask())

    def step(self):
        self._merge(self._ask())

    def state(self):
        return {"elite": [[t.to_dict(), c] for t, c in self.elite], "remote_state": self.remote_state,
                "remote_done": self.remote_done, "errors": self.errors, "rejected": self.rejected}

    def load_state(self, s):
        from app.modules.control_law import Node
        self.elite = [(Node.from_dict(d), c) for d, c in s["elite"]]
        self.remote_state, self.remote_done = s["remote_state"], s["remote_done"]
        self.errors, self.rejected = s["errors"], s["rejected"]
