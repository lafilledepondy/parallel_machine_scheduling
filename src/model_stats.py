# FICHIER FOURNI : NE PAS MODIFIER

"""Statistiques de la résolution d'une instance par un modèle, communes à tous les modèles.

Chaque fonction solve() des modèles renvoie (solution, stats) : solution vaut None si aucune
solution n'a été trouvée.
"""

from dataclasses import dataclass
from enum import Enum

from instance import Instance
from solution import Solution, check_solution

class Status(str, Enum):
    """Statuts possibles d'une résolution."""
    OPTIMAL = "OPTIMAL"          # solution prouvée optimale
    FEASIBLE = "FEASIBLE"        # solution trouvée, optimalité non prouvée (temps limite atteint)
    NO_SOLUTION = "NO_SOLUTION"  # aucune solution trouvée dans le temps limite
    INFEASIBLE = "INFEASIBLE"    # modèle prouvé irréalisable
    ERROR = "ERROR"              # autre statut renvoyé par le solveur

    def __str__(self):
        return self.value


class ModelName(str, Enum):
    """Noms possibles d'un modèle (sans le solveur)."""
    DISJ = "disj"
    FLOT = "flot"
    FLOT_IMPROVED = "flot_improved"
    PPC_INTERVALLES = "ppc_intervalles"
    PPC_AFFECTATION = "ppc_affectation"
    PPC_AFFECTATION_ELEMENT = "ppc_affectation_element"

    def __str__(self):
        return self.value


class SolverName(str, Enum):
    """Noms possibles d'un solveur."""
    GUROBI = "gurobi"
    HIGHS = "highs"
    CPSAT = "cpsat"

    def __str__(self):
        return self.value


@dataclass
class ModelStats:
    """Ce que le solveur dit de la résolution."""
    model: ModelName          # nom du modèle, ex. ModelName.FLOT_IMPROVED
    solver: SolverName        # solveur utilisé, ex. SolverName.HIGHS
    instance: str             # nom de l'instance
    status: Status            # statut, ex. Status.OPTIMAL (renvoyé par solve_model)
    objective: float | None   # valeur de la meilleure solution trouvée par le solveur
    bound: float | None       # meilleure borne inférieure prouvée par le solveur
    solve_time: float         # temps de résolution (s)
    num_variables: int        # nombre de variables du modèle
    num_constraints: int      # nombre de contraintes du modèle

    def __post_init__(self):
        if not isinstance(self.model, ModelName):
            raise TypeError(f"model doit être un ModelName (ex. ModelName.FLOT), pas {self.model!r}")
        if not isinstance(self.solver, SolverName):
            raise TypeError(f"solver doit être un SolverName (ex. SolverName.HIGHS), pas {self.solver!r}")
        if not isinstance(self.status, Status):
            raise TypeError(f"status doit être un Status (ex. Status.OPTIMAL), pas {self.status!r}")

    def gap(self) -> float | None:
        """Gap d'optimalité en % : 100 (objectif - borne) / objectif."""
        if self.status == Status.OPTIMAL:
            return 0.0
        if self.objective is None or self.bound is None or self.objective == 0:
            return None
        return 100 * (self.objective - self.bound) / self.objective


def snap(value: float) -> float:
    """Arrondit une valeur du solveur à l'entier le plus proche si elle en est très proche
    (ex. 110.99999999 -> 111).

    value : valeur renvoyée par le solveur
    """
    if abs(value - round(value)) <= 1e-6 * max(1, abs(value)):
        return round(value)
    return value


def format_result(inst: Instance, solution: Solution | None, stats: ModelStats) -> str:
    """Texte affiché à la fin d'une résolution (tâches et machines numérotées comme dans l'énoncé).

    inst     : instance
    solution : Solution, ou None
    stats    : ModelStats
    """
    gap = stats.gap()
    gap_text = "-" if gap is None else f"{gap:.2f}%"
    lines = [f"[{stats.model}, {stats.solver}] {stats.instance} : statut={stats.status}  objectif={stats.objective}  "
             f"borne={stats.bound}  gap={gap_text}  "
             f"résolution={stats.solve_time:.2f}s"]
    lines.append(f"    variables={stats.num_variables}, contraintes={stats.num_constraints}")
    if solution is not None:
        start = solution.start(inst)
        for k, sequence in enumerate(solution.sequences):
            tasks = " ".join(f"{j + 1}[{start[j]},{start[j] + inst.p[j]}]" for j in sequence)
            lines.append(f"    machine {k + 1} : {tasks}")
        lines.append(f"    valeur de la solution : {solution.objective}")
        errors = check_solution(inst, solution, stats.status == Status.OPTIMAL)
        lines.append("    vérification : " + ("OK" if not errors else "; ".join(errors)))
        value = solution.compute_objective(inst)
        if not errors and value < solution.objective:
            lines.append(f"    remarque : valeur recalculée sans temps mort {value} < valeur du solveur "
                         f"{solution.objective} (la solution du solveur contient des temps morts)")
    return "\n".join(lines)
