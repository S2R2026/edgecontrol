"""Opérateurs génétiques sur les arbres (figures 6, 7, 8)."""
from app.modules.control_law.primitives import PRIMITIVES
from app.modules.control_law.tree import Node, random_terminal, random_tree


def _replace(root, target_parent, target_index, new_subtree):
    if target_parent is None:
        return new_subtree
    target_parent.children[target_index] = new_subtree
    return root


def replicate(ind):
    """Réplication : copie à l'identique vers la génération suivante (figure 6)."""
    return ind.copy()


def crossover(a, b, rng, max_depth, tries=10):
    """Échange de sous-arbres aléatoires ; les deux enfants doivent respecter max_depth (figure 7)."""
    for _ in range(tries):
        c1, c2 = a.copy(), b.copy()
        n1, p1, i1, _ = rng.choice(list(c1.walk()))
        n2, p2, i2, _ = rng.choice(list(c2.walk()))
        c1 = _replace(c1, p1, i1, n2.copy())
        c2 = _replace(c2, p2, i2, n1.copy())
        if c1.depth() <= max_depth and c2.depth() <= max_depth:
            return c1, c2
    return a.copy(), b.copy()


def mutate(ind, rng, variables, max_depth):
    """Mutation (figure 8) : point / remplacement de sous-arbre / cut / grow."""
    tree = ind.copy()
    nodes = list(tree.walk())
    node, parent, index, level = rng.choice(nodes)
    kind = rng.choice(("point", "point", "subtree", "cut", "grow"))

    if kind == "point":
        if node.is_terminal():
            new = random_terminal(rng, variables)
            node.op, node.value, node.children = new.op, new.value, []
        else:
            arity = PRIMITIVES.get(node.op).arity
            same = [n for n, p in PRIMITIVES.items() if p.arity == arity and n != node.op]
            if same:
                node.op = rng.choice(same)  # fonction du même type : la profondeur est conservée
        return tree

    remaining = max(max_depth - level + 1, 1)
    if kind == "cut" and not node.is_terminal():
        return _replace(tree, parent, index, random_terminal(rng, variables))
    if kind == "grow" and node.is_terminal():
        return _replace(tree, parent, index, random_tree(rng, variables, min(remaining, 3), "full"))
    return _replace(tree, parent, index, random_tree(rng, variables, min(remaining, 4), "grow"))
