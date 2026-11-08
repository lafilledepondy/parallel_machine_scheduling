# FICHIER FOURNI : NE PAS MODIFIER

"""Création et résolution d'un modèle avec le solveur Gurobi (gurobipy)."""

import time

import gurobipy as gp
from gurobipy import GRB

from model_stats import Status, snap


def create_empty_model(verbose: bool) -> gp.Model:
    """Crée un modèle Gurobi vide.

    verbose : affiche le journal du solveur
    """
    env = gp.Env(empty=True)
    env.setParam("OutputFlag", 1 if verbose else 0)   # 0 : n'affiche rien, même pas la licence
    env.start()
    return gp.Model(env=env)


def solve_model(model: gp.Model, time_limit: float, threads: int) -> tuple[Status, float | None, float | None, float]:
    """Résout le modèle. Renvoie (statut, objectif, borne, temps de résolution).

    model      : modèle à résoudre
    time_limit : temps limite (s)
    threads    : nombre de threads
    """
    model.Params.TimeLimit = time_limit
    model.Params.Threads = threads
    model.Params.MIPGap = 0.0   # par défaut 1e-4 : on exige une optimalité prouvée
    start = time.perf_counter()
    model.optimize()
    solve_time = time.perf_counter() - start

    if model.Status == GRB.OPTIMAL:
        return Status.OPTIMAL, snap(model.ObjVal), snap(model.ObjBound), solve_time
    if model.Status in (GRB.INFEASIBLE, GRB.INF_OR_UNBD):
        return Status.INFEASIBLE, None, None, solve_time
    if model.SolCount > 0:   # temps limite atteint avec une solution
        return Status.FEASIBLE, snap(model.ObjVal), snap(model.ObjBound), solve_time
    return Status.NO_SOLUTION, None, None, solve_time
