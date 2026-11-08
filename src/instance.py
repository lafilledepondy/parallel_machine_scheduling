# FICHIER FOURNI : NE PAS MODIFIER

"""Données d'une instance de P||sum w_j C_j et lecture d'un fichier d'instance.

Convention d'indices dans tout le code :
  - tâches j = 0, ..., n-1 triées dans l'ordre WSPT (p_j/w_j croissant) : tâche j+1 de l'énoncé ;
  - machines k = 0, ..., m-1 : machine k+1 de l'énoncé.

Format d'un fichier d'instance (Kowalczyk & Leus, 2018) :
    6               <- ligne ignorée
    20 12           <- n (nombre de tâches), m (nombre de machines)
    98 0 0 4 0      <- une ligne par tâche : colonne 1 = durée p_j, colonne 4 = poids w_j
    ...
"""

from dataclasses import dataclass
from pathlib import Path


@dataclass
class Task:
    """Une tâche."""
    index: int       # indice j de la tâche (ordre WSPT)
    p: int           # durée p_j
    w: int           # poids w_j
    file_index: int  # position de la tâche dans le fichier de données (à partir de 0)


class Instance:
    """Une instance : m machines et n tâches triées dans l'ordre WSPT."""
    def __init__(self, name: str, m: int, tasks: list[Task]):
        self.name = name
        self.n = len(tasks)
        self.m = m
        self.tasks = tasks                   # triées dans l'ordre WSPT
        self.p = [t.p for t in tasks]        # p[j] = durée de la tâche j
        self.w = [t.w for t in tasks]        # w[j] = poids de la tâche j


def read_instance(path: str) -> Instance:
    """Lit un fichier d'instance et trie les tâches dans l'ordre WSPT.

    path : chemin du fichier d'instance
    """
    with open(path) as f:
        lines = [line.split() for line in f if line.strip()]
    n, m = int(lines[1][0]), int(lines[1][1])
    task_lines = lines[2:2 + n]
    p = [int(cols[0]) for cols in task_lines]   # durées, dans l'ordre du fichier
    w = [int(cols[3]) for cols in task_lines]   # poids, dans l'ordre du fichier

    order = sorted(range(n), key=lambda i: p[i] / w[i])   # positions triées par ratio p/w
    tasks = [Task(index=j, p=p[i], w=w[i], file_index=i) for j, i in enumerate(order)]
    return Instance(Path(path).stem, m, tasks)   # nom = nom du fichier sans .txt
