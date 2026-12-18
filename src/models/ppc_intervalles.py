"""PPC avec variables d'intervalle, résolue avec CP-SAT : FICHIER À COMPLÉTER.

À compléter : build_model et solve.

Exemple :
    python ppc_intervalles.py --instance data/exemple_E.txt
"""

# --- ADDED bcse of the structure of the folders
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
# ---

import argparse

from instance import Instance, read_instance
from model_stats import ModelName, ModelStats, SolverName,Status, format_result
from ortools_utils import create_empty_model, solve_model
from proprietes import horizon
from resultats import save_result
from solution import Solution


# ---------------------------------------------------------------------------------------------
# À COMPLÉTER
# ---------------------------------------------------------------------------------------------

def build_model(inst: Instance):
    """Construit la PPC.

    inst : instance (tâches j = 0, ..., n-1 dans l'ordre WSPT, durées inst.p, poids inst.w)

    Renvoie le modèle, suivi des variables dont solve a besoin pour reconstruire les séquences
    (machine de chaque tâche et date de début de chaque tâche).
    """
    # TODO
    # Étapes :
    #  1. Créer le modèle vide
    #  2. Calculer l'horizon T en appelant la méthode du fichier proprietes.py
    #  3. Créer les variables
    #  4. Ajouter les contraintes 
    #  5. Définir l'objectif
    #  6. Retourner le modèle et les variables, par exemple : return model, start, b
    model = create_empty_model()

    # L'horizon T est une borne supérieure sur les dates de fin.
    # Il est calculé grâce aux propriétés de l'instance.
    T = horizon(inst)
    print(T)

    n = len(inst.p)
    m = inst.m

    # Cntrt 9
    start = {}
    end = {}
    interval = {}

    for j in range(n):

        # Chaque tâche commence entre 0 et T - p[j].
        start[j] = model.NewIntVar(
            0, T - inst.p[j], f"start_{j}"
        )

        end[j] = model.NewIntVar(
            inst.p[j], T, f"end_{j}"
        )

        # Intervalle principal : la tâche doit être exécutée.
        # Sa durée est exactement p[j].
        interval[j] = model.NewIntervalVar(
            start[j],
            inst.p[j],
            end[j],
            f"interval_{j}"
        )

    # Cntrt10
    b = {}
    optional_intervals = {}

    for j in range(n):

        for k in range(m):

            # b[j,k] indique si la tâche j est affectée à k.
            b[j, k] = model.NewBoolVar(f"assign_{j}_{k}")

            # Un intervalle optionnel représente l'exécution
            # de j sur la machine k.
            #
            # Il partage les mêmes dates de début et de fin
            # que l'intervalle principal.
            optional_intervals[j, k] = (
                model.NewOptionalIntervalVar(
                    start[j],
                    inst.p[j],
                    end[j],
                    b[j, k],
                    f"optional_{j}_{k}"
                )
            )

    # Cntrt 11
    for j in range(n):

        model.AddExactlyOne(
            b[j, k] for k in range(m)
        )

    # Cntrt 12
    for k in range(m):

        model.AddNoOverlap(
            [
                optional_intervals[j, k]
                for j in range(n)
            ]
        )

    # Objectif 8
    model.Minimize(
        sum(
            inst.w[j] * end[j]
            for j in range(n)
        )
    )

    # On transmet au solveur tout ce dont il aura besoin
    # pour reconstruire l'ordonnancement.
    return model, start, b
    #raise NotImplementedError("build_model : à compléter")


# def solve(inst: Instance, time_limit: float, threads: int, verbose: bool) -> tuple[Solution | None, ModelStats]:
#     """Construit et résout le modèle.

#     inst       : instance
#     time_limit : temps limite (s)
#     threads    : nombre de threads
#     verbose    : affiche le journal du solveur

#     Renvoie (solution, stats) :
#     solution : Solution (séquence des tâches sur chaque machine et valeur de la solution),
#                ou None si aucune solution n'a été trouvée
#     stats    : ModelStats (statut, objectif, borne, temps et taille du modèle)
#     """
#     # TODO
#     #  1. Appeler build_model pour construire le modèle et les variables
#     #  2. Résoudre le modèle en appelant solve_model(model, time_limit, threads, verbose) ; récupérer le
#     #     solveur, le statut, l'objectif et la borne
#     #  3. Créer les statistiques (cf. les exemples dans les autres fichiers de code)
#     #  4. Calculer la solution
#     #       - Récupérer les valeurs des variables avec solver.value(...) et solver.boolean_value(...) ;
#     #       - Construire les séquences : sequences[k] = tâches de la machine k, triées par date de début ;
#     #       - Construire la solution
#     #  5. Retourner la solution et les statistiques, par exemple : return solution, stats
#     raise NotImplementedError("solve : à compléter")


def solve(inst: Instance, time_limit: float, threads: int, verbose: bool):
    # 1. Construction du modèle
    model, start, b = build_model(inst)

    # 2. Résolution du modèle
    solver, status, objective, bound, solve_time = solve_model(
        model, time_limit, threads, verbose
    )

    # 3. Création des statistiques
    stats = ModelStats(
        model=ModelName.PPC_INTERVALLES,
        solver=SolverName.CPSAT,
        instance=inst.name,
        status=status,
        objective=objective,
        bound=bound,
        solve_time=solve_time,
        num_variables=len(model.Proto().variables),
        num_constraints=len(model.Proto().constraints)
    )

    # 4. Si aucune solution n'a été trouvée
    if status not in (Status.OPTIMAL, Status.FEASIBLE):
        return None, stats

    # 5. Reconstruction des séquences de tâches sur les machines
    sequences = [[] for _ in range(inst.m)]

    for j in range(inst.n):
        for k in range(inst.m):
            if solver.Value(b[j, k]) == 1:
                sequences[k].append((solver.Value(start[j]), j))
                break

    # 6. Tri des tâches de chaque machine selon leur date de début
    sequences = [
        [j for _, j in sorted(machine_tasks)]
        for machine_tasks in sequences
    ]

    # 7. Création de la solution
    solution = Solution(
        sequences=sequences,
        objective=objective
    )

    return solution, stats

# ---------------------------------------------------------------------------------------------
# FOURNI (ne pas modifier)
# ---------------------------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="PPC avec variables d'intervalle avec CP-SAT.")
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
