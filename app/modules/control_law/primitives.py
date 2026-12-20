"""Nœuds fonctions de l'arbre (section 3.3) : sin, cos, exp, log, tan et + − × /.

Toutes les opérations sont « protégées » pour qu'un individu GP ne produise
jamais d'exception (division par zéro, log de négatif, overflow d'exp...).

POINT D'EXTENSION : ajouter une primitive =

    @primitive("tanh", arity=1)
    def p_tanh(x): return math.tanh(x)
"""
import math

from app.core.registry import Registry

PRIMITIVES = Registry("primitive")
_LIMIT = 1e6


class Primitive:
    def __init__(self, name, arity, fn, symbol=None):
        self.name, self.arity, self.fn = name, arity, fn
        self.symbol = symbol  # pour l'affichage infixe des opérateurs binaires

    def __call__(self, *args):
        return self.fn(*args)


def primitive(name, arity, symbol=None):
    def deco(fn):
        PRIMITIVES.register(name, Primitive(name, arity, fn, symbol))
        return fn
    return deco


def _clip(x):
    if x != x:  # NaN
        return 0.0
    return max(-_LIMIT, min(_LIMIT, x))


@primitive("add", 2, "+")
def p_add(a, b):
    return _clip(a + b)


@primitive("sub", 2, "-")
def p_sub(a, b):
    return _clip(a - b)


@primitive("mul", 2, "×")
def p_mul(a, b):
    return _clip(a * b)


@primitive("div", 2, "/")
def p_div(a, b):
    return _clip(a / b) if abs(b) > 1e-9 else 1.0


@primitive("sin", 1)
def p_sin(a):
    return math.sin(a)


@primitive("cos", 1)
def p_cos(a):
    return math.cos(a)


@primitive("exp", 1)
def p_exp(a):
    return math.exp(min(a, 20.0))


@primitive("log", 1)
def p_log(a):
    return math.log(abs(a)) if abs(a) > 1e-9 else 0.0


@primitive("tan", 1)
def p_tan(a):
    return _clip(math.tan(a))
