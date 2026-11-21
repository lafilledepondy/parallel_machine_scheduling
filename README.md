# Projet GOPP 2026 : $P||\sum_j w_jC_j$

Pour la partie programmation, le projet est en **Python** (version **3.10 ou plus récente**).

Pour la résolution des **programmes linéaires en nombres entiers (PLNE)**, les solveurs à utiliser sont [Gurobi](https://www.gurobi.com/) OU [HiGHS](https://highs.dev/). Gurobi nécessite une licence (gratuite pour les utilisateurs académiques - cliquer [ici](https://www.gurobi.com/academics)). HiGHS est libre et open-source.

Pour la résolution des problèmes de **programmation par contraintes (PPC)**, le solveur à utiliser est le solveur CP-SAT du logiciel [OR-Tools](https://developers.google.com/optimization?hl=fr). OR-Tools est libre et open-source.

## Quick Start

### Requirements

- Python 3.1+

### Installation

```bash
# Clone the repository (including the report submodule)
git clone --recurse-submodules https://github.com/lafilledepondy/parallel_machine_scheduling.git

cd parallel_machine_scheduling

# Create virtual environment
python3 -m venv venv
source venv/bin/activate # on Linux
# venv\Scripts\activate # on Windows

# Install dependencies
pip install -r requirements.txt
```

### Usage

```bash
python3 main.py
```

NOTE: run the models like:

```bash
python3 src/models/ppc_affectation_element.py     --instance data/instances/instance1_20_3_0.txt     --time-limit 300     --threads 4     --verbose
```

# TOTO

## Organisation

```
parallel_machine_scheduling/
├── data/
│ ├── exemple_E.txt instance de démonstration
│ └── instances/ instances à tester
├── src/ modules partagés et propriétés du problème
│ └── models/ modèles PLNE et PPC
├── tests/ tests automatisés
├── lancer_tests.py lance les modèles sur les instances
└── resultats/ résultats générés pendant les expérimentations
```

Lancer les commandes depuis la racine du dépôt. Les modèles et outils partagés sont rangés dans
`src/`; les scripts individuels doivent donc être lancés avec `PYTHONPATH=src`.

## Pour commencer

### Tutoriels

Deux mini-tutoriels sont disponibles dans le dossier `tutoriels/` :

- [Quelques notions pour programmer en Python](tutoriels/tutoriel_python.md) (les bases utiles pour le projet)
- [Utilisation des solveurs PLNE et PPC](tutoriels/tutoriel_solveurs.md) (Gurobi, HiGHS et OR-Tools).

### Installation des dépendances

#### Utilisation de votre ordinateur personnel

Si vous travaillez sur votre ordinateur personnel, il est recommandé d'utiliser un environnement virtuel Python (optionnel mais recommandé) pour isoler les dépendances du projet.

```bash
# crée un environnement virtuel dans le dossier myenv
python -m venv myenv
# active l'environnement virtuel (Linux/Mac)
source myenv/bin/activate
# active l'environnement virtuel (Windows)
myenv\Scripts\activate
```

Vérifier d'abord la version de Python avec `python --version` : il faut **Python 3.10 ou plus
récent**. Pour installer les packages, lancer dans le terminal (environnement virtuel activé) :

```bash
# CP-SAT (PPC) et export Excel des résultats
pip install ortools openpyxl
# si vous utilisez HiGHS pour les PLNE
pip install highspy
# si vous utilisez Gurobi pour les PLNE : remplacer 12 par la version de votre licence (cela peut être 13, 12, 11, …)
pip install "gurobipy==12.*"
```

La **version de `gurobipy` ne doit pas être plus récente que celle de votre
licence académique** ; le plus simple est d'installer la même version (indiquée pour chaque licence
sur le portail Gurobi). Sans licence, `gurobipy` fonctionne seulement sur de petits modèles.

L'utilisation de **VSCode ou d'un autre IDE** (si vous préférez) est recommandée pour éditer le code et lancer les commandes.
Pour **utiliser l'environnement virtuel dans VSCode**, il faut choisir l'interpréteur Python de l'environnement virtuel : `Ctrl+Shift+P`, puis
« Python: Select Interpreter », puis choisir le `python` de l'environnement : `myenv/bin/python` (Linux/Mac) ou
`myenv\Scripts\python.exe` (Windows) sur votre ordinateur. L'interpréteur utilisé s'affiche en
bas à droite de la fenêtre quand un fichier `.py` est ouvert.
Dans le terminal intégré de VSCode, l'environnement virtuel est activé automatiquement si l'interpréteur est bien choisi. Sinon, activer l'environnement virtuel avec la commande `source myenv/bin/activate` (Linux/Mac) ou `myenv\Scripts\activate` (Windows).

#### Utilisation d'un ordinateur du CREMI

Si vous travaillez sur les ordinateurs du CREMI, il est très fortement recommandé d'utiliser l'environnement virtuel déjà fourni dans le dossier `/net/ens/GOPP/envProjetGOPP`. Il contient toutes les dépendances nécessaires pour le projet. Pour l'activer, lancer la commande suivante dans le terminal :

```bash
# active l'environnement virtuel
source /net/ens/GOPP/envProjetGOPP/bin/activate
```

L'utilisation de **VSCode ou d'un autre IDE** (si vous préférez) est recommandée pour éditer le code et lancer les commandes. Pour **utiliser l'environnement virtuel dans VSCode**, il faut choisir l'interpréteur Python de l'environnement virtuel : `Ctrl+Shift+P`, puis
« Python: Select Interpreter », puis choisir le `python` de l'environnement :
`/net/ens/GOPP/envProjetGOPP/bin/python`. L'interpréteur utilisé s'affiche en bas à droite de la fenêtre quand un fichier `.py` est ouvert. Dans le terminal intégré de VSCode, l'environnement virtuel s'active généralement automatiquement. Sinon, activer l'environnement virtuel avec la commande `source /net/ens/GOPP/envProjetGOPP/bin/activate`.

### Description des fichiers

À compléter :

| Fichier                                 | À écrire                                                                                                                                |
| --------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------- |
| `src/proprietes.py`                     | borne H (questions 3(b) et 3(c)), dominances (question 4), fenêtres [a_j, b_j] (question 5(a)) ; l'horizon T (question 3(b)) est fourni |
| `src/models/plne_flot.py`               | PLNE flot, avec HiGHS ou Gurobi (au choix)                                                                                              |
| `src/models/ppc_intervalles.py`         | PPC avec variables d'intervalle (CP-SAT)                                                                                                |
| `src/models/ppc_affectation_element.py` | PPC par affectation avec la contrainte Element (CP-SAT)                                                                                 |

Dans chaque fichier, les fonctions à écrire contiennent des commentaires `TODO` qui indiquent les
étapes. Le reste du fichier est fourni.

Fournis (à utiliser, sans les modifier) :

| Fichier                                                                       | Contenu                                                                                                                                                                     |
| ----------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `src/instance.py`                                                             | lecture d'un fichier d'instance : `read_instance`                                                                                                                           |
| `src/solution.py`                                                             | `Solution` : séquence des tâches sur chaque machine, et sa vérification                                                                                                     |
| `src/models/plne_disjonctif_gurobi.py`, `src/models/plne_disjonctif_highs.py` | PLNE basé sur des disjonctions, déjà écrit (Gurobi et HiGHS)                                                                                                                |
| `src/highs_utils.py`, `src/gurobi_utils.py`, `src/ortools_utils.py`           | création d'un modèle vide et résolution d'un modèle pour chaque solveur                                                                                                     |
| `src/graphe_flot.py`                                                          | utilitaires pour le modèle flot : classe `ArcFlowGraph`, suppression des sommets inutiles (`remove_dead_ends`), décomposition du flot en séquences (`decompose_flow`)       |
| `src/model_stats.py`                                                          | `ModelStats` : résultat d'une résolution (statut, objectif, borne, temps) ; noms possibles des modèles (`ModelName`), des solveurs (`SolverName`) et des statuts (`Status`) |
| `lancer_tests.py`                                                             | lance tous les modèles sur toutes les instances (seule la liste `MODELS` peut être modifiée)                                                                                |
| `src/resultats.py`                                                            | enregistrement des résultats et export dans un fichier Excel                                                                                                                |

Données (dossier `data/`) :

- `exemple_E.txt` : l'exemple E de l'énoncé (valeur optimale : 111), pour tester un modèle ;
- 12 instances dans `data/instances/` : le nom donne le nombre de tâches n et le nombre de machines m,
  par exemple `instance6_50_5_0.txt` : n = 50 tâches, m = 5 machines ;
- `valeurs_optimales.xlsx` : valeur optimale de chacune de ces instances.

## Implémentation des modèles

### Ce qu'il faut écrire

Dans chaque fichier de modèle (`plne_flot.py`, `ppc_intervalles.py`,
`ppc_affectation_element.py`), la fonction `main` est fournie : elle lit l'instance,
appelle `solve`, affiche le résultat et l'enregistre. Il faut écrire :

| Fonction                     | Rôle                                                                                                                        |
| ---------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| `build_graph(inst, reduced)` | (modèle flot seulement) construire le graphe, complet ou réduit, et le renvoyer sous la forme d'un `ArcFlowGraph`           |
| `build_model(...)`           | construire le modèle (variables, objectif, contraintes) et renvoyer le modèle et les variables utiles pour lire la solution |
| `solve(...)`                 | appeler `build_model`, résoudre le modèle, puis renvoyer la solution et les statistiques                                    |

Les fonctions de `proprietes.py` servent à construire le graphe réduit du modèle flot
(option `--improved`, question 9(c)) :

| Fonction                 | Propriété                                        | Question                                 |
| ------------------------ | ------------------------------------------------ | ---------------------------------------- |
| `horizon` (fournie)      | horizon T : toutes les machines ont fini avant T | 3(b), inégalité (1)                      |
| `min_machine_completion` | borne H : chaque machine finit après H           | 3(b), inégalité (2), améliorée avec 3(c) |
| `dominances`             | ensembles J^-(j) et J^+(j)                       | 4                                        |
| `time_windows`           | fenêtres [a_j, b_j] des dates de début           | 5(a)                                     |

Les commentaires `TODO` de chaque fonction détaillent les étapes.

Conseil : tester chaque modèle d'abord sur `data/exemple_E.txt` (valeur optimale : 111).

### L'instance

`build_model` et `solve` reçoivent l'instance `inst` :

```python
# nombre de tâches, nombre de machines
inst.n, inst.m
# durée et poids de la tâche j
inst.p[j], inst.w[j]
# nom de l'instance
inst.name
```

Les tâches sont **triées dans l'ordre WSPT** (p_j/w_j croissant) et indicées à partir de 0 : la
tâche `j` du code est la tâche `j+1` de l'énoncé. Les machines sont indicées de 0 à m−1.

### `build_model` : construire le modèle

Créer le modèle vide avec la fonction `create_empty_model` du fichier `*_utils.py` du solveur
(`create_empty_model(verbose)` pour HiGHS et Gurobi, `create_empty_model()` pour CP-SAT), puis
ajouter les variables, l'objectif et les contraintes : voir le
[mini-tutoriel des solveurs](tutoriels/tutoriel_solveurs.md).

Pour le modèle flot, le solveur se choisit en décommentant la ligne d'import de `highs_utils` ou
de `gurobi_utils` en haut du fichier.

### `solve` : résoudre et renvoyer le résultat

Résoudre le modèle avec la fonction `solve_model` du fichier `*_utils.py` du solveur :

| Solveur | Appel                                              | Renvoie                                     |
| ------- | -------------------------------------------------- | ------------------------------------------- |
| HiGHS   | `solve_model(model, time_limit, threads)`          | `(statut, objectif, borne, temps)`          |
| Gurobi  | `solve_model(model, time_limit, threads)`          | `(statut, objectif, borne, temps)`          |
| CP-SAT  | `solve_model(model, time_limit, threads, verbose)` | `(solveur, statut, objectif, borne, temps)` |

L'objectif et la borne valent `None` si aucune solution n'a été trouvée. Le statut est une valeur
de `Status` (`model_stats.py`) :

| Statut        | Signification                                                 |
| ------------- | ------------------------------------------------------------- |
| `OPTIMAL`     | solution optimale prouvée                                     |
| `FEASIBLE`    | temps limite atteint avec une solution (non prouvée optimale) |
| `NO_SOLUTION` | temps limite atteint sans solution                            |
| `INFEASIBLE`  | modèle irréalisable (le modèle est incorrect)                 |
| `ERROR`       | autre statut du solveur                                       |

`solve` renvoie ensuite le couple `(solution, stats)` :

```python
# nom du modèle : une valeur de ModelName (model_stats.py)
stats = ModelStats(model=ModelName.FLOT,
                   # solveur : une valeur de SolverName (model_stats.py)
                   solver=SolverName.HIGHS,
                   instance=inst.name, status=statut, objective=objectif, bound=borne,
                   solve_time=temps_resolution,
                   # taille du modèle
                   num_variables=..., num_constraints=...)
# ou None si aucune solution
solution = Solution(sequences, objectif)
```

`sequences[k]` est la liste des tâches de la machine `k`, dans l'ordre d'exécution (les tâches
d'une machine s'exécutent sans temps mort). Elle se déduit de la valeur des variables : pour le
modèle flot, avec la fonction `decompose_flow` de `graphe_flot.py` ; pour les modèles PPC, en lisant
la valeur des variables avec le solveur renvoyé par `solve_model` (`solver.value(x)`).

### Tester un modèle sur une instance

```bash
PYTHONPATH=src python src/models/plne_flot.py --instance data/exemple_E.txt
PYTHONPATH=src python src/models/plne_flot.py --instance data/instances/instance1_20_3_0.txt --improved
```

| Option                       | Rôle                                                       | Par défaut  |
| ---------------------------- | ---------------------------------------------------------- | ----------- |
| `--instance fichier`         | fichier d'instance (obligatoire)                           |             |
| `--time-limit 300`           | temps limite en secondes                                   | 300         |
| `--threads 2`                | nombre de threads                                          | 1           |
| `--improved`                 | graphe réduit (modèle flot seulement)                      | non         |
| `--verbose` / `--no-verbose` | affiche / n'affiche pas le log du solveur dans le terminal | `--verbose` |
| `--output dossier`           | dossier des résultats                                      | `resultats` |

`PYTHONPATH=src python src/models/<fichier>.py --help` affiche ces options.

Par défaut, le log du solveur est affiché : il permet de suivre la résolution. L'option `--no-verbose` le masque.

Le résultat final s'affiche dans le terminal et est enregistré dans un fichier JSON dans le dossier `resultats/<modèle>/` :

```
[flot, highs] exemple_E : statut=OPTIMAL  objectif=111  borne=111  gap=0.00%  résolution=0.01s
    variables=25, contraintes=15
    machine 1 : 3[0,5] 5[5,8]
    machine 2 : 1[0,2] 2[2,4] 4[4,8]
    valeur de la solution : 111
    vérification : OK
Résultat enregistré dans resultats/flot/exemple_E.json
```

Chaque machine est affichée sous la forme `tâche[début,fin]` (tâches numérotées comme dans
l'énoncé). La ligne `vérification` recalcule la valeur de la solution à partir des séquences (sans
temps mort) : si elle est plus grande que l'objectif du solveur, le modèle ou l'écriture de la
solution est incorrect. Si elle est plus petite :

- si la solution est annoncée optimale (statut `OPTIMAL`), c'est une erreur : l'objectif est mal
  écrit ou la solution est mal lue ;
- sinon (temps limite atteint), la solution reste valide : la solution du solveur contenait des
  temps morts, et une ligne `remarque` l'indique. Cela ne peut arriver qu'avec un modèle qui
  autorise des temps morts (modèle disjonctif, PPC avec variables d'intervalle) ; avec le modèle
  flot ou la PPC par affectation, c'est le signe d'une erreur dans l'objectif ou dans la lecture de
  la solution.

## Expérimentations finales

### Lancer les tests sur toutes les instances

Le script `lancer_tests.py` lance chaque modèle sur chaque instance du dossier `data`, l'un après
l'autre :

```bash
# instances à 20 tâches seulement (utiliser pour tester le code avant de lancer toutes les instances)
python lancer_tests.py --threads 2 --n 20
# instances à 20 et 50 tâches seulement (utiliser pour tester le code avant de lancer toutes les instances)
python lancer_tests.py --threads 2 --n 20 50
# toutes les instances
python lancer_tests.py --threads 2
```

Les **modèles lancés sont listés en haut du fichier `lancer_tests.py`**, dans `MODELS` : commenter une ligne pour ne pas
lancer le modèle correspondant (par exemple un modèle pas encore écrit). Le modèle flot y figure
deux fois : sans `--improved` (graphe complet) et avec `--improved` (graphe réduit). Pour le modèle
disjonctif, garder la ligne du solveur utilisé (HiGHS ou Gurobi).

| Option             | Rôle                                            | Par défaut           |
| ------------------ | ----------------------------------------------- | -------------------- |
| `--time-limit 300` | temps limite en secondes, pour chaque exécution | 300                  |
| `--threads 2`      | nombre de threads                               | 2                    |
| `--n 20 50`        | nombres de tâches des instances à lancer        | toutes les instances |

Pendant la campagne, le terminal n'affiche que la commande lancée et la première ligne du résultat
de chaque exécution. Le journal complet de chaque exécution (log du solveur et résultat) est
enregistré dans `resultats/<modèle>/<instance>.log`, à côté du résultat : il permet de comprendre
un résultat inattendu. Si une exécution s'interrompt (erreur dans le code), son journal est
enregistré dans `resultats/erreurs/` et le terminal l'indique.

_HiGHS est nettement plus lent que Gurobi. Sur les plus
grosses instances, il peut ne trouver aucune solution dans le temps limite, même avec le graphe réduit._

Le **résultat de chaque exécution est enregistré dans `resultats/<modèle>/<instance>.json`** : relancer
un modèle sur la même instance écrase ce fichier, même avec un autre solveur. Pour **conserver les
résultats déjà obtenus**, copier si nécessaire le dossier `resultats/` avant de lancer une nouvelle
expérimentation :

```bash
# copie du dossier resultats dans resultats_sauvegarde
cp -r resultats resultats_sauvegarde
```

### Exporter les résultats dans un fichier Excel

Pour rassembler tous les résultats dans un fichier Excel, lancer la commande suivante depuis la racine du dépôt :

```bash
python src/resultats.py --results resultats --excel resultats.xlsx
```

Les indicateurs demandés dans la partie D sont à
calculer à partir de ce fichier.

## License

MIT License - see [LICENSE](LICENSE) for details
