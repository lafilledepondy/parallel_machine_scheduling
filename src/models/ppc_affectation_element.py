"""PPC par affectation avec la contrainte Element (variables m_j, C_j, L_kj), résolue avec CP-SAT :
FICHIER À COMPLÉTER.

À compléter : build_model et solve.

Exemple :
    python ppc_affectation_element.py --instance data/exemple_E.txt
"""

# --- ADDED bcse of the structure of the folders
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
# ---

import argparse

from instance import Instance, read_instance
from model_stats import ModelName, ModelStats, SolverName, Status, format_result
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

    Renvoie (model, machine) :
    model   : modèle CP-SAT
    machine : variables machine[j] (machine m_j de la tâche j), dont solve a besoin pour
              reconstruire les séquences
    """
    # TODO
    # Étapes :
    #  1. Créer le modèle vide avec create_empty_model()
    #  2. Calculer l'horizon T en appelant la méthode du fichier proprietes.py
    #  3. Créer les variables, avec machine[j] (machine m_j de la tâche j), C[j] (date de fin de la tâche j) et
    #     L[k][j] (durée cumulée des tâches de {0, ..., j} affectées à la machine k) ;
    #  4. Ajouter les contraintes (contrainte Element : model.add_element) ;
    #  5. Définir objectif : min sum_j w_j C_j
    #  6. Retourner le modèle et les variables, par exemple : return model, machine
        
    model = create_empty_model()

    T = horizon(inst)
    print(T)

    m_j = [
        model.NewIntVar(0, inst.m - 1, f"m_{j}")
        for j in range(inst.n)
    ]

    C_j = [
        model.NewIntVar(0, T, f"C_{j}")
        for j in range(inst.n)
    ]

    # L[k][j+1] : cumulative duration on machine k
    # L[k][0] = 0 is the initial condition
    # (10b:ctr4)
    L_kj = [
        [0] + [
            model.NewIntVar(0, T, f"L_{k}_{j}")
            for j in range(inst.n)
        ]
        for k in range(inst.m)
    ]    

    # p[k][j] = 1 iff task j is assigned to machine k
    p_kj = [
        [
            model.NewBoolVar(f"p_{k}_{j}")
            for j in range(inst.n)
        ]
        for k in range(inst.m)
    ]

    # (10b:ctr1)
    for k in range(inst.m):
        for j in range(inst.n):
            # Link p_kj[k][j] to machine[j] == k
            model.Add(
                m_j[j] == k
            ).OnlyEnforceIf(p_kj[k][j])

            model.Add(
                m_j[j] != k
            ).OnlyEnforceIf(p_kj[k][j].Not())

            # L[k][j+1]
            model.Add(
                L_kj[k][j + 1] == L_kj[k][j] + inst.p[j] * p_kj[k][j]
            )

    # (10b:ctr2)
    for j in range(inst.n):
        model.AddElement(
            m_j[j],
            [L_kj[k][j + 1] for k in range(inst.m)],
            C_j[j]
        )

    # (10b:ctr3) & (10b:ctr5) & (10b:ctr6): Already enforced

    model.Minimize(
        sum(
            inst.w[j] * C_j[j]
            for j in range(inst.n)
        )
    )

    # raise NotImplementedError("build_model : à compléter")
    return model, m_j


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
    # TODO
    #  1. Appeler build_model pour construire le modèle et les variables
    model, machine = build_model(inst)

    #  2. Résoudre le modèle en appelant solve_model(model, time_limit, threads, verbose) ; récupérer le
    #     solveur, le statut, l'objectif et la borne
    solver, status, objective, bound, solve_time = solve_model(
        model, time_limit, threads, verbose
    )

    #  3. Créer les statistiques (cf. les exemples dans les autres fichiers de code)
    proto = model.Proto()
    stats = ModelStats(
        model=ModelName.PPC_AFFECTATION_ELEMENT,
        solver=SolverName.CPSAT,
        instance=getattr(inst, "name", str(inst)),
        status=status,
        objective=objective,
        bound=bound,
        solve_time=solve_time,
        num_variables=len(proto.variables),
        num_constraints=len(proto.constraints),
    )

    #  4. Calculer la solution
        #       - Récupérer les valeurs des variables machine[j] avec solver.value(...) ;
        #       - Construire les séquences : sequences[k] = tâches affectées à la machine k, dans l'ordre
        #         des indices (ordre WSPT) ;
        #       - Construire la solution
    solution = None

    if status in (Status.OPTIMAL, Status.FEASIBLE):
        if objective is None:
            raise RuntimeError("Le solveur a trouvé une solution sans valeur objective.")

        assigned_machines = [solver.Value(machine[j]) for j in range(inst.n)]

        sequences = [[] for _ in range(inst.m)]
        for j, k in enumerate(assigned_machines):
            sequences[k].append(j)

        solution = Solution(
            sequences=sequences,
            objective=objective
        )

        #  5. Retourner la solution et les statistiques, par exemple : return solution, stats
        # raise NotImplementedError("solve : à compléter")
        return solution, stats


# ---------------------------------------------------------------------------------------------
# FOURNI (ne pas modifier)
# ---------------------------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="PPC par affectation avec la contrainte Element avec CP-SAT.")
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
