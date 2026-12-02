"""PLNE flot : FICHIER À COMPLÉTER.

À compléter : build_graph, build_model et solve, avec HiGHS ou avec Gurobi (au choix).

Exemple :
    python plne_flot.py --instance data/exemple_E.txt
"""
# --- ADDED bcse of the structure of the folders
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
# ---

import argparse

# Solveur au choix : décommenter l'une des deux lignes
# from highs_utils import create_empty_model, solve_model
from gurobi_utils import create_empty_model, solve_model
from graphe_flot import ArcFlowGraph, decompose_flow, remove_dead_ends
from instance import Instance, read_instance
from model_stats import ModelName, ModelStats, SolverName, format_result
from proprietes import horizon
from resultats import save_result
from solution import Solution


# ---------------------------------------------------------------------------------------------
# À COMPLÉTER
# ---------------------------------------------------------------------------------------------

def build_graph(inst: Instance, reduced: bool) -> ArcFlowGraph:
    """Construit le graphe complet ou réduit.

    inst    : instance (tâches j = 0, ..., n-1 dans l'ordre WSPT, durées inst.p)
    reduced : True : graphe réduit, False : graphe complet

    Renvoie le graphe ArcFlowGraph(T, nodes, task_arcs, end_arcs) (voir graphe_flot.py).
    """
    # TODO
    # Structures à construire (voir ArcFlowGraph dans graphe_flot.py) :
    #   nodes     : liste des sommets (instants), dont 0 et T               ex. [0, 2, 4, 10]
    #   task_arcs : liste de triplets (q, q + p_j, j), un par arc de tâche  ex. [(0, 2, 0), (2, 4, 1)]
    #   end_arcs  : liste des origines q des arcs de fin (q, T)             ex. [2, 4]
    #
    # Étapes :
    #  1. Calculer l'horizon T en appelant la méthode du fichier proprietes.py
    #  2. Créer les sommets et arcs de tâche, construits ensemble, tâche par tâche.
    #     Les sommets sont des instants (pas de temps). Les instants où la tâche j peut commencer
    #     ne dépendent que des instants obtenus avec les tâches précédentes : il suffit donc de
    #     garder UN SEUL ensemble d'instants, mis à jour à chaque tâche, sans stocker tous les Q_j.
    #     On le représente par une liste de booléens :
    #
    #       reachable = [False] * (T + 1)   # reachable[q] vaut True si l'instant q est atteint
    #       reachable[0] = True             # au départ : Q_0 = {0}
    #
    #     Au début de l'itération j (tâche j du code = tâche j+1 de l'énoncé), reachable représente
    #     Q_j : les instants où la tâche j peut commencer. Pour chaque tâche j = 0, ..., n-1 :
    #       a) ajouter les arcs correspondant à la tâche j (si reduced est True, ne pas créer certains arcs de tâche selon les propriétés prouvées dans la partie A) ;
    #       b) mettre à jour reachable avec les instants atteignables après l'exécution de la tâche j
    #     À la fin de la boucle, reachable représente Q_n.
    #  3. Créer la liste des sommets nodes
    #  4. Créer la liste des arcs de fin end_arcs (si reduced est True, créer uniquement les arcs de fin pertinents par rapport aux propriétés prouvées dans la partie A)
    #  5. Si reduced est True : supprimer les sommets et les arcs devenus inutiles avec la fonction
    #     remove_dead_ends de graphe_flot.py : nodes, task_arcs, end_arcs = remove_dead_ends(T, nodes, task_arcs, end_arcs)
    #  6. Construire le graphe et le retourner, i.e. return ArcFlowGraph(T, nodes, task_arcs, end_arcs)
    # raise NotImplementedError("build_graph : à compléter")

    T = horizon(inst)

    reachable = [False] * (T + 1)
    reachable[0] = True

    task_arcs = []

    for j in range(len(inst.p)):
        new_reachable = reachable.copy()
        for q in range(T + 1):
            if reachable[q] and q + inst.p[j] <= T:
                r = q + inst.p[j]
                task_arcs.append((q, r, j))
                new_reachable[r] = True

        reachable = new_reachable

    nodes = []

    for q in range(T + 1):
        if reachable[q]:
            nodes.append(q)

    end_arcs = []

    for q in nodes:
        if q < T:
            end_arcs.append(q)

    return ArcFlowGraph(T, nodes, task_arcs, end_arcs)


def build_model(inst: Instance, improved: bool, verbose: bool):
    """Construit le graphe puis le PLNE.

    inst     : instance (tâches j = 0, ..., n-1 dans l'ordre WSPT, durées inst.p, poids inst.w)
    improved : graphe réduit (option --improved)
    verbose  : affiche le journal du solveur

    Renvoie (model, graph, x, z) :
    model : modèle du solveur choisi
    graph : graphe construit par build_graph
    x     : variables des arcs de tâche, x[(q, r, j)] pour chaque arc (q, r, j) de graph.task_arcs
    z     : variables des arcs de fin, z[q] pour chaque origine q de graph.end_arcs
    """
    # TODO
    # Étapes :
    #  1. Créer le graphe en appelant la méthode build_graph(inst, improved)
    #  2. Créer le modèle vide
    #  3. Créer les variables avec x[(q, r, j)] pour chaque arc de tâche (q, r, j) et z[q] pour chaque arc de fin (q, T);
    #  4. Définir l'objectif ;
    #  5. Ajouter les contraintes
    #  6. Retourner le modèle, le graphe et les variables, par exemple : return model, graph, x, z
    # raise NotImplementedError("build_model : à compléter")

    graph = build_graph(inst, improved)

    model = create_empty_model(verbose)

    # Binary variables for task arcs
    x = {}

    for (q, r, j) in graph.task_arcs:
        x[(q, r, j)] = model.addVar(
            vtype="B",
            name=f"x_{q}_{r}_{j}"
        )
    z = {}

    for q in graph.end_arcs:
        z[q] = model.addVar(
            lb=0,
            vtype="C",
            name=f"z_{q}"
        )


    objective = 0

    for (q, r, j) in graph.task_arcs:
        objective += inst.w[j] * r * x[(q, r, j)]

    model.setObjective(objective, sense=1) #!!! Gurobi uses 1 for minimization and -1 for maximization

    # (9a:ctr1) 
    for j in range(len(inst.p)):
        task_sum = 0
        for (q, r, task) in graph.task_arcs:
            if task == j:
                task_sum += x[(q, r, task)]
        model.addConstr(task_sum == 1)

    # (9a:ctr2) Flow conservation at intermediate nodes
    for q in graph.nodes:
        if q != 0 and q != graph.T:
            outgoing = 0
            incoming = 0
            # Outgoing task arcs
            for (i, r, j) in graph.task_arcs:
                if i == q:
                    outgoing += x[(i, r, j)]
            # Outgoing end arc
            if q in z:
                outgoing += z[q]
            # Incoming task arcs
            for (i, r, j) in graph.task_arcs:
                if r == q:
                    incoming += x[(i, r, j)]
            model.addConstr(outgoing == incoming)

    # (9a:ctr3)
    source_flow = 0
    for (q, r, j) in graph.task_arcs:
        if q == 0:
            source_flow += x[(q, r, j)]
    if 0 in z:
        source_flow += z[0]
    model.addConstr(source_flow == inst.m)

    # (9a:ctr4)
    sink_flow = 0
    for q in graph.end_arcs:
        sink_flow += z[q]
    model.addConstr(sink_flow == inst.m)

    # (9a:ctr5) & (9a:ctr6): Already enforced

    return model, graph, x, z



def solve(inst: Instance, time_limit: float, threads: int, verbose: bool,
          improved: bool) -> tuple[Solution | None, ModelStats]:
    """Construit et résout le modèle.

    inst       : instance
    time_limit : temps limite (s)
    threads    : nombre de threads
    verbose    : affiche le journal du solveur
    improved   : graphe réduit (option --improved)

    Renvoie (solution, stats) :
    solution : Solution (séquence des tâches sur chaque machine et valeur de la solution),
               ou None si aucune solution n'a été trouvée
    stats    : ModelStats (statut, objectif, borne, temps et taille du modèle)
    """
    # TODO
    #  1. Appeler build_model pour construire le modèle, le graphe et les variables
    #  2. Résoudre le modèle en appelant solve_model(model, time_limit, threads) ; récupérer le statut, l'objectif
    #     et la borne
    #  3. Créer les statistiques (cf. les exemples dans les autres fichiers de code)
    #  4. Calculer la solution
    #       - Récupérer les valeurs des variables de flot x et z (x_values et z_values) ;
    #       - Décomposer le flot en séquences de tâches en utilisant la fonction decompose_flow; sequences = decompose_flow(inst, graph, x_values, z_values)
    #       - Construire la solution
    #  5. Retourner la solution et les statistiques, par exemple : return solution, stats
    # raise NotImplementedError("solve : à compléter")

    model, graph, x, z = build_model(inst, improved, verbose)

    status, objective, bound, solve_time = solve_model(
        model, time_limit, threads
    )

    if improved:
        model_name = ModelName.FLOT_IMPROVED
    else:
        model_name = ModelName.FLOT

    stats = ModelStats(
        model=model_name,
        solver=SolverName.GUROBI,
        instance=inst.name,
        status=status,
        objective=objective,
        bound=bound,
        solve_time=solve_time,
        num_variables=model.NumVars,
        num_constraints=model.NumConstrs
    )

    if objective is None:
        return None, stats

    x_values = {}
    for arc in x:
        x_values[arc] = x[arc].X

    z_values = {}
    for arc in z:
        z_values[arc] = z[arc].X

    sequences = decompose_flow(inst, graph, x_values, z_values)
    solution = Solution(sequences, objective)

    return solution, stats


# ---------------------------------------------------------------------------------------------
# FOURNI (ne pas modifier)
# ---------------------------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="PLNE flot avec HiGHS ou Gurobi.")
    parser.add_argument("--instance", required=True, help="fichier d'instance (ex. data/exemple_E.txt)")
    parser.add_argument("--time-limit", type=float, default=300, help="temps limite en secondes (défaut : 300)")
    parser.add_argument("--threads", type=int, default=1, help="nombre de threads (défaut : 1)")
    parser.add_argument("--improved", action="store_true", help="graphe réduit")
    parser.add_argument("--verbose", action=argparse.BooleanOptionalAction, default=True,
                        help="affiche le journal du solveur (défaut : oui ; --no-verbose pour ne pas l'afficher)")
    parser.add_argument("--output", default="resultats", help="dossier des résultats (défaut : resultats)")
    args = parser.parse_args()

    inst = read_instance(args.instance)
    solution, stats = solve(inst, args.time_limit, args.threads, args.verbose, args.improved)
    print(format_result(inst, solution, stats))
    path = save_result(inst, args.instance, solution, stats, args.time_limit, args.threads, args.output)
    print(f"Résultat enregistré dans {path}")


if __name__ == "__main__":
    main()
