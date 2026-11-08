# FICHIER FOURNI : NE PAS MODIFIER (sauf le TODO optionnel)

"""PLNE basé sur des disjonctions, résolu avec HiGHS (syntaxe du tutoriel).

    min  sum_j w_j C_j                                                    (D.1)
    s.c. sum_k x_jk = 1                        pour tout j                (D.2)
         y_ij + y_ji >= x_ik + x_jk - 1        pour tout i < j, tout k    (D.3)
         C_j >= C_i + p_j - T (1 - y_ij)       pour tout i != j           (D.4)
         C_j >= p_j                            pour tout j                (D.5)
         x_jk, y_ij binaires ; C_j continue                               (D.6)

"""

import argparse

import highspy as hp

from instance import Instance, read_instance
from highs_utils import create_empty_model, solve_model
from model_stats import ModelName, ModelStats, SolverName, format_result
from proprietes import horizon
from resultats import save_result
from solution import Solution


def build_model(inst: Instance, verbose: bool):
    """Construit le PLNE.

    inst     : instance
    verbose  : affiche le journal du solveur

    Renvoie (model, x, C) :
    model : modèle du solveur
    x     : variables x[j, k] (1 si la tâche j est sur la machine k)
    C     : variables C[j] (date de fin de la tâche j)
    """
    n, m, p, w = inst.n, inst.m, inst.p, inst.w
    T = horizon(inst)
    model = create_empty_model(verbose)

    # Variables (D.6)
    pairs_jk = [(j, k) for j in range(n) for k in range(m)]
    pairs_ij = [(i, j) for i in range(n) for j in range(n) if i != j]
    x = model.addBinaries(pairs_jk, name=[f"x_{j}_{k}" for j, k in pairs_jk])
    y = model.addBinaries(pairs_ij, name=[f"y_{i}_{j}" for i, j in pairs_ij])
    C = model.addVariables(range(n), lb=0, type=hp.HighsVarType.kContinuous, name=[f"C_{j}" for j in range(n)])

    # (D.1)
    model.setObjective(model.qsum(w[j] * C[j] for j in range(n)), sense=hp.ObjSense.kMinimize)

    # (D.2)
    model.addConstrs((model.qsum(x[j, k] for k in range(m)) == 1 for j in range(n)), name_prefix="D2_")

    # (D.3)
    model.addConstrs((y[i, j] + y[j, i] >= x[i, k] + x[j, k] - 1
                      for i in range(n) for j in range(i + 1, n) for k in range(m)), name_prefix="D3_")

    # (D.4) grand M = T
    model.addConstrs((C[j] >= C[i] + p[j] - T * (1 - y[i, j])
                      for i in range(n) for j in range(n) if i != j), name_prefix="D4_")

    # (D.5)
    model.addConstrs((C[j] >= p[j] for j in range(n)), name_prefix="D5_")

    # règle WSPT
    for i in range(n):
        for j in range(i + 1, n):
            model.changeColBounds(y[j, i].index, 0, 0)
    # TODO : Optionnel : ajouter des contraintes pour briser les symétries d'affectation des premières tâches aux machines


    return model, x, C


def solve(inst: Instance, time_limit: float, threads: int, verbose: bool) -> tuple[Solution | None, ModelStats]:
    """Construit et résout le modèle.

    inst       : instance
    time_limit : temps limite (s)
    threads    : nombre de threads
    verbose    : affiche le journal du solveur

    Renvoie (solution, stats) :
    solution : Solution (séquence des tâches sur chaque machine et valeur de la solution),
               ou None si aucune solution n'a été trouvée
    stats    : ModelStats (statut, objectif, borne, temps et taille du modèle)
    """
    model, x, C = build_model(inst, verbose)

    solver_status, obj, best_bound, t_solve = solve_model(model, time_limit, threads)
    stats = ModelStats(model=ModelName.DISJ,
                       solver=SolverName.HIGHS,
                       instance=inst.name, status=solver_status, objective=obj, bound=best_bound,
                       solve_time=t_solve,
                       num_variables=model.getNumCol(), num_constraints=model.getNumRow())

    solution = None
    if obj is not None:
        x_values = model.vals(x)   # valeurs de toutes les variables x (dictionnaire)
        C_values = model.vals(C)
        # machine k : tâches j avec x_jk = 1, triées par date de fin C_j
        sequences = []
        for k in range(inst.m):
            tasks = [j for j in range(inst.n) if x_values[j, k] > 0.5]
            tasks.sort(key=lambda j: C_values[j])
            sequences.append(tasks)
        solution = Solution(sequences, obj)
    return solution, stats


def main():
    parser = argparse.ArgumentParser(description="PLNE disjonctif avec HiGHS.")
    parser.add_argument("--instance", required=True, help="fichier d'instance (ex. data/exemple_E.txt)")
    parser.add_argument("--time-limit", type=float, default=300, help="temps limite en secondes (défaut : 300)")
    parser.add_argument("--threads", type=int, default=1, help="nombre de threads (défaut : 1)")
    parser.add_argument("--verbose", action=argparse.BooleanOptionalAction, default=True,
                        help="affiche le journal du solveur (défaut : oui ; --no-verbose pour ne pas l'afficher)")
    parser.add_argument("--output", default="resultats", help="dossier des résultats (défaut : resultats)")
    args = parser.parse_args()

    inst = read_instance(args.instance)
    solution, stats = solve(inst, args.time_limit, args.threads, args.verbose)
    print(format_result(inst, solution, stats))
    path = save_result(inst, args.instance, solution, stats, args.time_limit, args.threads, args.output)
    print(f"Résultat enregistré dans {path}")


if __name__ == "__main__":
    main()
