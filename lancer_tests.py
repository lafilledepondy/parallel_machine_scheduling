# FICHIER FOURNI : NE PAS MODIFIER, sauf la liste MODELS (modèles à lancer)

"""Lance chaque modèle de la liste MODELS sur chaque instance du dossier data, l'un après l'autre.

Chaque exécution enregistre son résultat dans resultats/<modèle>/<instance>.json, et son journal
complet (journal du solveur et résultat affiché) dans resultats/<modèle>/<instance>.log. Le terminal
n'affiche que la commande lancée et la première ligne du résultat.

Exemples :
    python lancer_tests.py --threads 2
    python lancer_tests.py --threads 2 --n 20 50   (instances à 20 et 50 tâches)
"""

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

# Modèles à lancer : commenter (#) les lignes des modèles à ne pas lancer
MODELS = [
    # ["plne_disjonctif_highs.py"],
    # ["plne_disjonctif_gurobi.py"],
    # ["plne_flot.py"],
    ["plne_flot.py", "--improved"],
    # ["ppc_intervalles.py"],
    # ["ppc_affectation_element.py"],
]

# première ligne du résultat affiché par un modèle : [modèle, solveur] instance : statut=...
RESULT_LINE = re.compile(r"^\[(\w+), (\w+)\] ")
ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description="Lance tous les modèles sur toutes les instances.")
    parser.add_argument("--time-limit", type=float, default=300, help="temps limite en secondes (défaut : 300)")
    parser.add_argument("--threads", type=int, default=2, help="nombre de threads (défaut : 2)")
    parser.add_argument("--n", type=int, nargs="+", help="nombres de tâches des instances à lancer (défaut : toutes)")
    args = parser.parse_args()

    environment = os.environ.copy()
    source_path = str(ROOT / "src")
    if environment.get("PYTHONPATH"):
        source_path += os.pathsep + environment["PYTHONPATH"]
    environment["PYTHONPATH"] = source_path

    for instance in sorted((ROOT / "data" / "instances").glob("instance*.txt")):
        n = int(instance.stem.split("_")[1])   # instance1_50_3_0 : n = 50
        if args.n is not None and n not in args.n:
            continue
        for model in MODELS:
            # sys.executable : le même python que celui qui lance ce script
            script_path = Path("src") / "models" / model[0]
            command = [sys.executable, str(script_path)] + model[1:] + ["--instance", str(instance.relative_to(ROOT)),
                                                  "--time-limit", str(args.time_limit),
                                                  "--threads", str(args.threads),
                                                  "--verbose"]   # avec le journal du solveur
            print(" ".join(command[1:]), flush=True)
            # toute la sortie de l'exécution (journal du solveur, résultat, erreurs) est récupérée
            result = subprocess.run(command, cwd=ROOT, env=environment,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            lines = result.stdout.splitlines()
            result_lines = [line for line in lines if RESULT_LINE.match(line)]

            # journal enregistré à côté du résultat : resultats/<modèle>/<instance>.log
            if result_lines:
                model_name = RESULT_LINE.match(result_lines[-1]).group(1)
                log_file = ROOT / "resultats" / model_name / f"{instance.stem}.log"
            else:   # exécution interrompue avant la fin : resultats/erreurs/<script>__<instance>.log
                script = Path(model[0]).stem + "".join("_" + arg.lstrip("-") for arg in model[1:])
                log_file = ROOT / "resultats" / "erreurs" / f"{script_path.stem}__{instance.stem}.log"
            log_file.parent.mkdir(parents=True, exist_ok=True)
            log_file.write_text(result.stdout)

            if result_lines:
                print("    " + result_lines[-1], flush=True)
            if result.returncode != 0:
                print(f"    ERREUR : exécution interrompue (voir {log_file})", flush=True)

    print("Pour rassembler les résultats : python src/resultats.py --results resultats --excel resultats.xlsx")


if __name__ == "__main__":
    main()
