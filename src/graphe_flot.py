# FICHIER FOURNI : NE PAS MODIFIER

"""Graphe du modèle flot.

Les sommets sont des instants. L'arc de tâche (q, q + p_j, j) signifie « la tâche j s'exécute de q
à q + p_j » ; l'arc de fin (q, T) signifie « la machine ne fait plus rien après q ».
Les tâches sont indicées 0, ..., n-1 dans l'ordre WSPT.
"""

from dataclasses import dataclass

from instance import Instance


@dataclass
class ArcFlowGraph:
    """Graphe du modèle flot."""
    T: int                                  # horizon (dernier sommet)
    nodes: list[int]                        # sommets
    task_arcs: list[tuple[int, int, int]]   # arcs de tâche (q, q + p_j, j)
    end_arcs: list[int]                     # origine q de chaque arc de fin (q, T)


def remove_dead_ends(T: int, nodes: list[int], task_arcs: list[tuple[int, int, int]],
                     end_arcs: list[int]) -> tuple[list[int], list[tuple[int, int, int]], list[int]]:
    """Supprime, jusqu'à ce qu'il n'y en ait plus, les sommets q != T sans arc sortant
    et les sommets q != 0 sans arc entrant, ainsi que leurs arcs.

    T         : horizon
    nodes     : sommets
    task_arcs : arcs de tâche (q, r, j)
    end_arcs  : origines q des arcs de fin (q, T)
    """
    while True:
        nb_out = {q: 0 for q in nodes}
        nb_in = {q: 0 for q in nodes}
        for q, r, j in task_arcs:
            nb_out[q] += 1
            nb_in[r] += 1
        for q in end_arcs:
            nb_out[q] += 1
            nb_in[T] += 1
        dead = {q for q in nodes if (q != T and nb_out[q] == 0) or (q != 0 and nb_in[q] == 0)}
        if not dead:
            return nodes, task_arcs, end_arcs
        nodes = [q for q in nodes if q not in dead]
        task_arcs = [(q, r, j) for q, r, j in task_arcs if q not in dead and r not in dead]
        end_arcs = [q for q in end_arcs if q not in dead]


def decompose_flow(inst: Instance, graph: ArcFlowGraph, task_values: dict[tuple[int, int, int], float],
                   end_values: dict[int, float]) -> list[list[int]]:
    """Décompose le flot en m chemins de 0 à T : chaque chemin donne la séquence d'une machine.

    inst        : instance
    graph       : graphe du modèle
    task_values : task_values[(q, r, j)] = valeur du flot sur l'arc de tâche (q, r, j) avec r = q + p_j
    end_values  : end_values[q] = valeur du flot sur l'arc de fin (q, T)
    """
    # used[q] = listes d'arcs utilisés qui partent de q, sous la forme (sommet d'arrivée, tâche)
    used = {q: [] for q in graph.nodes}
    for (q, r, j), value in task_values.items():
        if value > 0.5:
            used[q].append((r, j))
    for q, value in end_values.items():
        for _ in range(round(value)):
            used[q].append((graph.T, None))   # arc de fin : pas de tâche

    sequences = []
    for k in range(inst.m):
        sequence = []
        q = 0
        while q != graph.T:
            if not used[q]:
                raise ValueError(f"flot incorrect : aucun arc utilisé ne sort du sommet {q}")
            r, j = used[q].pop()
            if j is not None:
                sequence.append(j)
            q = r
        sequences.append(sequence)
    return sequences
