"""Propriétés du problème utilisées par les modèles : FICHIER À COMPLÉTER.

À compléter : min_machine_completion, dominances et time_windows.
Les tâches sont indicées j = 0, ..., n-1 dans l'ordre WSPT (durées inst.p, poids inst.w).

Correspondance avec les questions de l'énoncé (partie A) :
    horizon                 question 3(b), inégalité (1)
    min_machine_completion  question 3(b), inégalité (2), améliorée avec la question 3(c)
    dominances              question 4
    time_windows            question 5(a)
Ces propriétés servent à réduire le graphe du modèle flot (question 9(c)).
"""

import math

from instance import Instance


# ---------------------------------------------------------------------------------------------
# FOURNI (ne pas modifier)
# ---------------------------------------------------------------------------------------------

def horizon(inst: Instance) -> int:
    """T = partie entière de (sum_j p_j + (m-1) max_j p_j) / m (question 3(b), inégalité (1)) :
    dans un ordonnancement optimal, toutes les machines ont fini avant T."""
    return (sum(inst.p) + (inst.m - 1) * max(inst.p)) // inst.m


# ---------------------------------------------------------------------------------------------
# À COMPLÉTER
# ---------------------------------------------------------------------------------------------

def min_machine_completion(inst: Instance) -> int:
    """Renvoie H (entier) : dans un ordonnancement optimal, la dernière tâche d'une machine finit après H
    (question 3(b), inégalité (2), améliorée avec la question 3(c))."""
    # TODO : renvoyer un entier (math.ceil(x) : arrondi supérieur de x)
    # raise NotImplementedError("min_machine_completion : à compléter")
    
    durations = sorted(inst.p, reverse=True)
    p_2 = durations[1]   # second_largest

    m = inst.m
    sum_p_j = sum(inst.p)

    H = (sum_p_j - (m-1) * p_2) / m 
    return H


def dominances(inst: Instance) -> tuple[list[list[int]], list[list[int]]]:
    """Renvoie (before, after) : before[j] = J^-(j) et after[j] = J^+(j), listes de tâches (question 4)."""
    before = [[] for j in range(inst.n)]   # before[j] : liste des indices i des tâches de J^-(j)
    after = [[] for j in range(inst.n)]    # after[j]  : liste des indices i des tâches de J^+(j)

    # TODO : pour chaque couple de tâches (i, j), i != j, ajouter i à before[j] et j à after[i]
    #        si i domine j
    # raise NotImplementedError("dominances : à compléter")

    for i in range(inst.n):
        for j in range(inst.n):
            if i == j:
                continue
            if (inst.p[i] <= inst.p[j]
                    and inst.w[i] >= inst.w[j]
                    and (inst.p[i] < inst.p[j]
                         or inst.w[i] > inst.w[j])): # look at the truth table in the report Q4(b)
                before[j].append(i)
                after[i].append(j)    

    return before, after


def time_windows(inst: Instance) -> tuple[list[int], list[int]]:
    """Renvoie (a, b) : a[j] et b[j] = dates de DÉBUT au plus tôt et au plus tard de la tâche j (question 5(a))."""
    T = horizon(inst)
    a = [0] * inst.n   # a[j] : date de début au plus tôt de la tâche j (entier)
    b = [T] * inst.n   # b[j] : date de début au plus tard de la tâche j (entier)

    # TODO : calculer a[j] et b[j] pour chaque tâche j en utilisant les dominances (before, after) et les durées inst.p.
    # Il faut appeler la fonction dominances(inst) pour obtenir before et after.
    # raise NotImplementedError("time_windows : à compléter")
    
    before, after = dominances(inst)

    for j in range(inst.n):
        nb_before = len(before[j])
        # a_j
        if nb_before < inst.m: #J-(j) < m
            a[j] = 0 

        else: #sinon
            durations_before = sorted(inst.p[i] for i in before[j])
            k = nb_before - inst.m + 1 #incide de p[... is the k]

            bound1 = (sum(durations_before[:k]) + inst.m - 1) // inst.m
            bound2 = durations_before[k - 1]

            a[j] = max(bound1, bound2)

        # b_j
        durations_after = [inst.p[i] for i in after[j]]
        durations_after.append(inst.p[j])

        bound1 = (sum(durations_after) + inst.m - 1) // inst.m
        bound2 = max(durations_after)

        b[j] = T - max(bound1, bound2)    
    return a, b
