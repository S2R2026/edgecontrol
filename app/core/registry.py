"""Registre générique : point d'extension interne des modules.

Exemple : le module `plants` tient un registre de dynamiques ; pour ajouter un
nouveau type de plant, on écrit une classe dans plants/dynamics.py décorée par
`@DYNAMICS.register("nom")` — rien d'autre à modifier.
"""


class Registry:
    def __init__(self, kind):
        self.kind = kind
        self._items = {}

    def register(self, name, obj=None):
        if obj is not None:
            self._items[name] = obj
            return obj

        def deco(o):
            self._items[name] = o
            return o
        return deco

    def get(self, name):
        try:
            return self._items[name]
        except KeyError:
            raise KeyError(f"{self.kind} inconnu : '{name}'. Disponibles : {sorted(self._items)}")

    def names(self):
        return list(self._items)

    def items(self):
        return list(self._items.items())

    def __contains__(self, name):
        return name in self._items
