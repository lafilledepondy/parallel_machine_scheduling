# FICHIER FOURNI : NE PAS MODIFIER

"""Solution d'une instance, commune à tous les modèles.

Une solution est la séquence des tâches sur chaque machine. Les tâches d'une machine
s'exécutent sans temps mort : les dates de début et de fin s'en déduisent.
"""

from dataclasses import dataclass

from instance import Instance


@dataclass
class Solution:
    """Séquence des tâches sur chaque machine et valeur annoncée par le modèle."""
    sequences: list[list[int]]   # sequences[k] = tâches de la machine k, dans l'ordre d'exécution
    objective: float             # valeur de la solution annoncée par le modèle

    def start(self, inst: Instance) -> list[int]:
        """Dates de début S_j (chaque tâche commence à la fin de la précédente)."""
        start = [0] * inst.n
        for sequence in self.sequences:
            t = 0
            for j in sequence:
                start[j] = t
                t += inst.p[j]
        return start

    def compute_objective(self, inst: Instance) -> int:
        """Valeur sum_j w_j C_j recalculée à partir des séquences."""
        start = self.start(inst)
        return sum(inst.w[j] * (start[j] + inst.p[j]) for j in range(inst.n))


def check_solution(inst: Instance, solution: Solution, optimal: bool) -> list[str]:
    """Liste des erreurs de la solution (liste vide si la solution est correcte).

    inst     : instance
    solution : solution à vérifier
    optimal  : True si le solveur annonce la solution optimale
    """
    errors = []
    if len(solution.sequences) != inst.m:
        errors.append(f"{len(solution.sequences)} séquences pour {inst.m} machines")
    tasks = sorted(j for sequence in solution.sequences for j in sequence)
    if tasks != list(range(inst.n)):
        errors.append("chaque tâche doit apparaître exactement une fois dans les séquences")
        return errors
    value = solution.compute_objective(inst)
    if value > solution.objective:
        errors.append(f"valeur recalculée {value} > valeur annoncée {solution.objective} : modèle "
                      "probablement incorrect (tâches qui se chevauchent, objectif mal écrit...)")
    # valeur recalculée < valeur annoncée : autorisé si le temps limite est atteint (la solution du
    # solveur contient des temps morts, que les séquences suppriment), impossible pour une solution optimale
    if value < solution.objective and optimal:
        errors.append(f"valeur recalculée {value} < valeur annoncée {solution.objective} alors que la "
                      "solution est annoncée optimale : objectif mal écrit ou solution mal lue")
    return errors
