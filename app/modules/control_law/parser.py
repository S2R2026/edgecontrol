"""Analyse d'une loi écrite à la main (simulateur, agents, LLM) en arbre Node.

Grammaire (sans eval) :
    expr   := term (('+' | '-') term)*
    term   := unary (('*' | '/' | '×') unary)*
    unary  := '-' unary | atom
    atom   := nombre | variable | fonction '(' expr ')' | '(' expr ')'
Variables : e, ie (∫e), de (de/dt), a0..a9 (alias α0..α9).
Fonctions : toute primitive d'arité 1 du registre (sin, cos, exp, log, tan, ...).
"""
import re

from .primitives import PRIMITIVES
from .tree import Node

_TOKEN = re.compile(r"\s*(?:(\d+\.?\d*(?:[eE][-+]?\d+)?|\.\d+)|([A-Za-zα_][A-Za-z0-9_]*)|(.))")
_VARS = re.compile(r"^(e|ie|de|a[0-9])$")
MAX_LEN = 2000


class ParseError(ValueError):
    pass


def _tokens(text):
    if len(text) > MAX_LEN:
        raise ParseError("Expression trop longue")
    text = text.replace("×", "*").replace("−", "-").replace("·", "*")
    out, pos = [], 0
    while pos < len(text):
        m = _TOKEN.match(text, pos)
        if not m or m.end() == pos:
            break
        num, name, sym = m.groups()
        pos = m.end()
        if num is not None:
            out.append(("num", float(num)))
        elif name is not None:
            out.append(("name", name.replace("α", "a")))
        elif sym and not sym.isspace():
            out.append(("sym", sym))
    out.append(("end", None))
    return out


class _Parser:
    def __init__(self, text):
        self.t = _tokens(text)
        self.i = 0

    def peek(self):
        return self.t[self.i]

    def take(self, kind=None, val=None):
        tok = self.t[self.i]
        if (kind and tok[0] != kind) or (val is not None and tok[1] != val):
            raise ParseError(f"Attendu {val or kind}, trouvé {tok[1]!r}")
        self.i += 1
        return tok

    def expr(self):
        node = self.term()
        while self.peek() in (("sym", "+"), ("sym", "-")):
            op = "add" if self.take()[1] == "+" else "sub"
            node = Node(op, [node, self.term()])
        return node

    def term(self):
        node = self.unary()
        while self.peek() in (("sym", "*"), ("sym", "/")):
            op = "mul" if self.take()[1] == "*" else "div"
            node = Node(op, [node, self.unary()])
        return node

    def unary(self):
        if self.peek() == ("sym", "-"):
            self.take()
            inner = self.unary()
            if inner.op == "const":
                return Node("const", value=-inner.value)
            return Node("mul", [Node("const", value=-1.0), inner])
        if self.peek() == ("sym", "+"):
            self.take()
        return self.atom()

    def atom(self):
        kind, val = self.peek()
        if kind == "num":
            self.take()
            return Node("const", value=val)
        if kind == "name":
            self.take()
            if self.peek() == ("sym", "("):
                if val not in PRIMITIVES or PRIMITIVES.get(val).arity != 1:
                    raise ParseError(f"Fonction inconnue : {val}")
                self.take("sym", "(")
                arg = self.expr()
                self.take("sym", ")")
                return Node(val, [arg])
            if not _VARS.match(val):
                raise ParseError(f"Variable inconnue : {val} (autorisées : e, ie, de, a0..a9)")
            return Node("var", value=val)
        if (kind, val) == ("sym", "("):
            self.take()
            node = self.expr()
            self.take("sym", ")")
            return node
        raise ParseError(f"Symbole inattendu : {val!r}")


def parse(text):
    """Retourne un Node ; lève ParseError avec un message lisible."""
    if not text or not text.strip():
        raise ParseError("Expression vide")
    p = _Parser(text)
    node = p.expr()
    if p.peek()[0] != "end":
        raise ParseError(f"Texte en trop : {p.peek()[1]!r}")
    if node.depth() > 25:
        raise ParseError("Expression trop profonde")
    return node


def to_expression(node):
    """Inverse lisible par parse() (notation ASCII)."""
    if node.op == "const":
        return repr(round(node.value, 6))
    if node.op == "var":
        return node.value
    sym = {"add": "+", "sub": "-", "mul": "*", "div": "/"}.get(node.op)
    if sym:
        return f"({to_expression(node.children[0])} {sym} {to_expression(node.children[1])})"
    return f"{node.op}({to_expression(node.children[0])})"


def pid_tree(kp, ki, kd):
    """σ = Kp·e + Ki·∫e + Kd·de/dt sous forme d'arbre."""
    term = lambda k, v: Node("mul", [Node("const", value=round(k, 6)), Node("var", value=v)])
    return Node("add", [Node("add", [term(kp, "e"), term(ki, "ie")]), term(kd, "de")])
