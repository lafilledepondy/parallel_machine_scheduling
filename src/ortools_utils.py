# FICHIER FOURNI : NE PAS MODIFIER

"""Création et résolution d'un modèle de PPC avec CP-SAT (OR-Tools)."""

import time

from ortools.sat.python import cp_model

from model_stats import Status, snap


def create_empty_model() -> cp_model.CpModel:
    """Crée un modèle CP-SAT vide."""
    return cp_model.CpModel()


def solve_model(model: cp_model.CpModel, time_limit: float, threads: int,
                verbose: bool) -> tuple[cp_model.CpSolver, Status, float | None, float | None, float]:
    """Résout le modèle. Renvoie (solveur, statut, objectif, borne, temps de résolution) ;
    le solveur sert ensuite à lire la valeur des variables.

    model      : modèle à résoudre
    time_limit : temps limite (s)
    threads    : nombre de threads
    verbose    : affiche le journal du solveur
    """
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = time_limit
    solver.parameters.num_workers = threads
    solver.parameters.log_search_progress = verbose
    start = time.perf_counter()
    status = solver.solve(model)
    solve_time = time.perf_counter() - start

    if status == cp_model.OPTIMAL:
        return (solver, Status.OPTIMAL, snap(solver.objective_value), snap(solver.best_objective_bound),
                solve_time)
    if status == cp_model.FEASIBLE:
        return (solver, Status.FEASIBLE, snap(solver.objective_value), snap(solver.best_objective_bound),
                solve_time)
    if status == cp_model.INFEASIBLE:
        return solver, Status.INFEASIBLE, None, None, solve_time
    if status == cp_model.UNKNOWN:   # temps limite atteint sans solution
        return solver, Status.NO_SOLUTION, None, None, solve_time
    return solver, Status.ERROR, None, None, solve_time
