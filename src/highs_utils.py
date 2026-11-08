# FICHIER FOURNI : NE PAS MODIFIER

"""Création et résolution d'un modèle avec le solveur HiGHS (highspy)."""

import time

import highspy as hp

from model_stats import Status, snap


def create_empty_model(verbose: bool) -> hp.Highs:
    """Crée un modèle HiGHS vide.

    verbose : affiche le journal du solveur
    """
    model = hp.Highs()
    model.setOptionValue('output_flag', verbose)   # affichage du journal du solveur
    return model


def solve_model(model: hp.Highs, time_limit: float, threads: int) -> tuple[Status, float | None, float | None, float]:
    """Résout le modèle. Renvoie (statut, objectif, borne, temps de résolution).

    model      : modèle à résoudre
    time_limit : temps limite (s)
    threads    : nombre de threads
    """
    model.setOptionValue('time_limit', float(time_limit))
    model.setOptionValue('threads', threads)
    model.setOptionValue('mip_rel_gap', 0.0)   # par défaut 1e-4 : on exige une optimalité prouvée
    start = time.perf_counter()
    model.run()
    solve_time = time.perf_counter() - start

    info = model.getInfo()
    model_status = model.getModelStatus()
    if model_status == hp.HighsModelStatus.kOptimal:
        return Status.OPTIMAL, snap(info.objective_function_value), snap(info.mip_dual_bound), solve_time
    if model_status == hp.HighsModelStatus.kInfeasible:
        return Status.INFEASIBLE, None, None, solve_time
    if info.primal_solution_status == hp.kSolutionStatusFeasible:   # temps limite atteint avec une solution
        return Status.FEASIBLE, snap(info.objective_function_value), snap(info.mip_dual_bound), solve_time
    return Status.NO_SOLUTION, None, None, solve_time
