"""PPC par affectation avec la contrainte Element (variables m_j, C_j, L_kj), résolue avec CP-SAT :
FICHIER À COMPLÉTER.

À compléter : build_model et solve.

Exemple :
    python ppc_affectation_element.py --instance data/exemple_E.txt
"""

import argparse

from instance import Instance, read_instance
from model_stats import ModelName, ModelStats, SolverName, format_result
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
    #  5. Définir l'objectif ;
    #  6. Retourner le modèle et les variables, par exemple : return model, machine
    raise NotImplementedError("build_model : à compléter")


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
    #  2. Résoudre le modèle en appelant solve_model(model, time_limit, threads, verbose) ; récupérer le
    #     solveur, le statut, l'objectif et la borne
    #  3. Créer les statistiques (cf. les exemples dans les autres fichiers de code)
    #  4. Calculer la solution
    #       - Récupérer les valeurs des variables machine[j] avec solver.value(...) ;
    #       - Construire les séquences : sequences[k] = tâches affectées à la machine k, dans l'ordre
    #         des indices (ordre WSPT) ;
    #       - Construire la solution
    #  5. Retourner la solution et les statistiques, par exemple : return solution, stats
    raise NotImplementedError("solve : à compléter")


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
