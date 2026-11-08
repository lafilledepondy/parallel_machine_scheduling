# FICHIER FOURNI : NE PAS MODIFIER

"""Résultats des exécutions (un modèle sur une instance).

- save_result : enregistre le résultat d'une exécution dans un fichier JSON (appelé par les modèles) ;
- lancé en ligne de commande, rassemble tous les fichiers JSON dans un fichier Excel, une ligne par
  exécution. Aucun indicateur n'est calculé : l'analyse des résultats est à faire à partir de ce fichier.

Exemple :
    python resultats.py --results resultats --excel resultats_bruts.xlsx
"""

import argparse
import json
from datetime import datetime
from pathlib import Path

from instance import Instance
from model_stats import ModelStats, Status
from solution import Solution, check_solution


def save_result(inst: Instance, instance_file: str, solution: Solution | None, stats: ModelStats, time_limit: float,
                threads: int, output_dir: str) -> Path:
    """Écrit le fichier <output_dir>/<modèle>/<instance>.json et renvoie son chemin.

    inst          : instance
    instance_file : fichier d'instance donné en ligne de commande
    solution      : Solution, ou None
    stats         : ModelStats
    time_limit    : temps limite (s), enregistré dans le JSON
    threads       : nombre de threads, enregistré dans le JSON
    output_dir    : dossier des résultats
    """
    if solution is None:
        solution_data = None
        errors = []
    else:
        # tâches numérotées comme dans le fichier d'instance (1 = première ligne de tâche)
        sequences = [[inst.tasks[j].file_index + 1 for j in seq] for seq in solution.sequences]
        solution_data = {"sequences": sequences, "objectif": solution.objective}
        errors = check_solution(inst, solution, stats.status == Status.OPTIMAL)

    data = {
        "instance": {"nom": inst.name, "fichier": instance_file, "n": inst.n, "m": inst.m},
        "modele": stats.model,
        "solveur": stats.solver,
        "parametres": {"temps_limite": time_limit, "threads": threads},
        "date": datetime.now().isoformat(timespec="seconds"),
        "statistiques": {"statut": stats.status, "objectif": stats.objective, "borne": stats.bound,
                         "gap": stats.gap(),
                         "temps_resolution": round(stats.solve_time, 3),
                         "variables": stats.num_variables, "contraintes": stats.num_constraints},
        "solution": solution_data,
        "verification": {"valide": not errors, "erreurs": errors},
    }
    path = Path(output_dir) / stats.model / f"{inst.name}.json"
    path.parent.mkdir(parents=True, exist_ok=True)   # crée les dossiers si besoin
    with open(path, "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return path


def load_results(output_dir: str) -> list[dict]:
    """Relit tous les fichiers JSON du dossier et de ses sous-dossiers.

    output_dir : dossier des résultats
    """
    results = []
    for path in sorted(Path(output_dir).rglob("*.json")):
        with open(path) as f:
            results.append(json.load(f))
    return results


HEADER = ["instance", "n", "m", "modele", "solveur", "temps_limite", "threads",
          "statut", "objectif", "borne", "gap_solveur", "temps_resolution",
          "variables", "contraintes", "solution_valide", "date"]


def to_row(result: dict) -> list:
    """Ligne du fichier Excel (colonnes dans l'ordre de HEADER) pour un résultat JSON.

    result : contenu d'un fichier JSON de résultat
    """
    instance = result["instance"]
    stats = result["statistiques"]
    valid = None
    if result["solution"] is not None:
        valid = result["verification"]["valide"]
    return [instance["nom"], instance["n"], instance["m"], result["modele"],
            result["solveur"],
            result["parametres"]["temps_limite"], result["parametres"]["threads"],
            stats["statut"], stats["objectif"], stats["borne"], stats["gap"],
            stats["temps_resolution"],
            stats["variables"], stats["contraintes"],
            valid, result["date"]]


def main():
    parser = argparse.ArgumentParser(description="Rassemble les résultats JSON dans un fichier Excel.")
    parser.add_argument("--results", required=True, help="dossier contenant les résultats JSON (ex. resultats)")
    parser.add_argument("--excel", required=True, help="fichier Excel à créer (ex. resultats_bruts.xlsx)")
    args = parser.parse_args()

    from openpyxl import Workbook   # importé ici : seul l'export Excel a besoin d'openpyxl

    results = load_results(args.results)
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "resultats"
    sheet.append(HEADER)
    for result in results:
        sheet.append(to_row(result))
    workbook.save(args.excel)
    print(f"{len(results)} résultats écrits dans {args.excel}")


if __name__ == "__main__":
    main()
