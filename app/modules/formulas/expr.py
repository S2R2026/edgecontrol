"""Compilateur d'expressions sûr pour les formules d'utilisateurs.

Une formule est une expression Python *restreinte* :

    nombres, variables autorisées (selon le type de formule), + − × / ** %, comparaisons
    (< <= > >= == !=), and / or / not, « a if condition else b », et les fonctions
    sin cos tan exp log sqrt abs tanh sign min max clip(x, lo, hi) sat(x, lim) step(x) pow(x, y)

Tout le reste est refusé à la compilation : attributs (x.y), indices (x[0]), lambda,
compréhensions, chaînes, appels à autre chose que les fonctions listées, noms inconnus.
L'arbre est vérifié nœud par nœud (liste blanche), les constantes entières deviennent des
flottants (2**10**10 ne peut donc pas monopoliser le processeur : il déborde immédiatement),
et l'évaluation se fait sans builtins. Une erreur de calcul (division par zéro, débordement,
log d'un négatif) donne NaN au lieu d'interrompre la simulation.
"""
import ast
import math

MAX_LEN = 600
MAX_NODES = 300


class FormulaError(ValueError):
    pass


def _safe(fn):
    def wrapped(*a):
        try:
            return fn(*a)
        except (ValueError, OverflowError, ZeroDivisionError):
            return math.nan
    return wrapped


FUNCTIONS = {
    "sin": math.sin, "cos": math.cos, "tan": math.tan, "tanh": math.tanh,
    "exp": _safe(lambda x: math.exp(min(x, 700.0))), "log": _safe(math.log), "sqrt": _safe(math.sqrt),
    "abs": abs, "min": min, "max": max, "sign": lambda x: (x > 0) - (x < 0),
    "clip": lambda x, lo, hi: max(lo, min(hi, x)), "sat": lambda x, lim: max(-lim, min(lim, x)),
    "step": lambda x: 1.0 if x >= 0 else 0.0, "pow": _safe(lambda x, y: math.pow(x, y)),
}
CONSTANTS = {"pi": math.pi}
_ARITY = {"min": None, "max": None, "clip": 3, "sat": 2, "pow": 2}

_ALLOWED = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.BoolOp, ast.Compare, ast.IfExp, ast.Call,
            ast.Name, ast.Constant, ast.Load,
            ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.Mod, ast.USub, ast.UAdd, ast.Not,
            ast.And, ast.Or, ast.Lt, ast.LtE, ast.Gt, ast.GtE, ast.Eq, ast.NotEq)


class _Floats(ast.NodeTransformer):
    def visit_Constant(self, node):
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            raise FormulaError("Seuls les nombres sont autorisés comme constantes")
        return ast.copy_location(ast.Constant(float(node.value)), node)


def check(text, variables):
    """Analyse et vérifie l'expression ; renvoie l'arbre prêt à compiler. Lève FormulaError."""
    if not isinstance(text, str) or not text.strip():
        raise FormulaError("Expression vide")
    if len(text) > MAX_LEN:
        raise FormulaError(f"Expression trop longue (max {MAX_LEN} caractères)")
    try:
        tree = ast.parse(text.strip().replace("^", "**"), mode="eval")
    except SyntaxError as e:
        raise FormulaError(f"Syntaxe invalide (colonne {e.offset}) : {e.msg}")
    nodes = list(ast.walk(tree))
    if len(nodes) > MAX_NODES:
        raise FormulaError("Expression trop complexe")
    allowed_names = set(variables) | set(FUNCTIONS) | set(CONSTANTS)
    for n in nodes:
        if not isinstance(n, _ALLOWED):
            raise FormulaError(f"Élément non autorisé : {type(n).__name__}")
        if isinstance(n, ast.Name) and n.id not in allowed_names:
            raise FormulaError(f"Nom inconnu : « {n.id} ». Variables possibles : {', '.join(sorted(variables))}")
        if isinstance(n, ast.Call):
            if not isinstance(n.func, ast.Name) or n.func.id not in FUNCTIONS or n.keywords:
                raise FormulaError("Seules les fonctions de la liste sont autorisées, sans argument nommé")
            arity = _ARITY.get(n.func.id, 1)
            if arity is not None and len(n.args) != arity:
                raise FormulaError(f"{n.func.id}() attend {arity} argument(s)")
            if arity is None and len(n.args) < 2:
                raise FormulaError(f"{n.func.id}() attend au moins 2 arguments")
        if isinstance(n, ast.Name) and n.id in FUNCTIONS and not any(
                isinstance(p, ast.Call) and p.func is n for p in nodes):
            raise FormulaError(f"{n.id} est une fonction : écrivez {n.id}(…)")
    return ast.fix_missing_locations(_Floats().visit(tree))


def compile_expr(text, variables):
    """Fonction env(dict) -> float. Les variables absentes de env valent 0."""
    tree = check(text, variables)
    code = compile(tree, "<formule>", "eval")
    glb = {"__builtins__": {}, **FUNCTIONS, **CONSTANTS}
    names = sorted(set(variables))

    def fn(env):
        local = {k: env.get(k, 0.0) for k in names}
        try:
            v = eval(code, glb, local)  # noqa: S307 — arbre vérifié par liste blanche, sans builtins
            return float(v)
        except (ValueError, OverflowError, ZeroDivisionError, TypeError):
            return math.nan
    fn.source = text
    return fn
