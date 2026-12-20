"""Arbre d'expression d'une loi de commande (figure 3).

La racine produit le signal d'actionnement σ ; les feuilles sont des
composantes des capteurs (α0, α1, ..., erreur e = ϑ − α0) ou des constantes.
"""
import random
import re

from .primitives import PRIMITIVES

_VAR_RE = re.compile(r"^[a-z][a-z0-9_]{0,15}$")


def terminals_for(state_dim, pid_terms=False):
    """Feuilles variables disponibles pour un plant de dimension `state_dim`.

    pid_terms=True ajoute ie (∫e dt) et de (de/dt), calculés par la simulation.
    """
    base = ["e"] + [f"a{i}" for i in range(state_dim)]
    return base + ["ie", "de"] if pid_terms else base


class Node:
    __slots__ = ("op", "children", "value")

    def __init__(self, op, children=None, value=None):
        # op ∈ PRIMITIVES | 'var' | 'const'
        self.op = op
        self.children = children or []
        self.value = value

    # ------------------------------------------------------------ évaluation
    def evaluate(self, env):
        if self.op == "const":
            return self.value
        if self.op == "var":
            return env.get(self.value, 0.0)
        prim = PRIMITIVES.get(self.op)
        return prim(*(c.evaluate(env) for c in self.children))

    def compile(self):
        """Compile l'arbre en fonction Python (≈10× plus rapide que evaluate).

        Le code est généré uniquement à partir de nœuds validés (opérateurs
        enregistrés, noms de variables contrôlés, constantes float) : aucune
        chaîne utilisateur n'est évaluée.
        """
        ns = {f"_p_{name}": prim.fn for name, prim in PRIMITIVES.items()}
        ns["__builtins__"] = {}
        src = f"lambda env: {self._code()}"
        return eval(compile(src, "<control_law>", "eval"), ns)  # noqa: S307

    def _code(self):
        if self.op == "const":
            return repr(float(self.value))
        if self.op == "var":
            if not _VAR_RE.match(self.value):
                raise ValueError(f"Nom de variable invalide : {self.value!r}")
            return f"env.get({self.value!r}, 0.0)"
        PRIMITIVES.get(self.op)
        return f"_p_{self.op}({', '.join(c._code() for c in self.children)})"

    # ------------------------------------------------------------ structure
    def depth(self):
        return 1 + max((c.depth() for c in self.children), default=0)

    def size(self):
        return 1 + sum(c.size() for c in self.children)

    def is_terminal(self):
        return self.op in ("var", "const")

    def walk(self, parent=None, index=None, level=1):
        """Itère (nœud, parent, index_dans_parent, profondeur)."""
        yield self, parent, index, level
        for i, c in enumerate(self.children):
            yield from c.walk(self, i, level + 1)

    def copy(self):
        return Node(self.op, [c.copy() for c in self.children], self.value)

    def variables(self):
        return {n.value for n, *_ in self.walk() if n.op == "var"}

    # ------------------------------------------------------------ (dé)sérialisation
    def to_dict(self):
        if self.op == "const":
            return {"c": round(self.value, 6)}
        if self.op == "var":
            return {"v": self.value}
        return {"op": self.op, "args": [c.to_dict() for c in self.children]}

    @classmethod
    def from_dict(cls, d):
        if "c" in d:
            return cls("const", value=float(d["c"]))
        if "v" in d:
            if not _VAR_RE.match(d["v"]):
                raise ValueError("variable invalide")
            return cls("var", value=d["v"])
        prim = PRIMITIVES.get(d["op"])
        if len(d["args"]) != prim.arity:
            raise ValueError(f"arité incorrecte pour {d['op']}")
        return cls(d["op"], [cls.from_dict(a) for a in d["args"]])

    def __str__(self):
        if self.op == "const":
            return f"{self.value:.3g}"
        if self.op == "var":
            return {"e": "e", "ie": "∫e", "de": "ė"}.get(self.value, self.value.replace("a", "α", 1))
        prim = PRIMITIVES.get(self.op)
        if prim.symbol and prim.arity == 2:
            return f"({self.children[0]} {prim.symbol} {self.children[1]})"
        return f"{self.op}({', '.join(str(c) for c in self.children)})"

    def key(self):
        """Clé canonique pour détecter les doublons dans la population."""
        return str(self.to_dict())


# ---------------------------------------------------------------- génération aléatoire
def random_terminal(rng, variables, const_range=(-5.0, 5.0), p_const=0.3):
    if rng.random() < p_const:
        return Node("const", value=round(rng.uniform(*const_range), 3))
    return Node("var", value=rng.choice(variables))


def random_tree(rng: random.Random, variables, max_depth, method="grow", functions=None):
    """Génère un arbre valide de profondeur ≤ max_depth ('grow' ou 'full')."""
    functions = functions or PRIMITIVES.names()
    if max_depth <= 1:
        return random_terminal(rng, variables)
    if method == "grow" and rng.random() < 0.3:
        return random_terminal(rng, variables)
    op = rng.choice(functions)
    prim = PRIMITIVES.get(op)
    return Node(op, [random_tree(rng, variables, max_depth - 1, method, functions) for _ in range(prim.arity)])
