# TP - Multiprocessing en Python

## TP 2 - Architecture Boss / Minions

### Fonctionnement général

Le projet suit une architecture client-serveur avec trois rôles :

- **Le Manager** (`QueueManager`) : c'est le serveur central. Il crée et partage deux files d'attente sur le réseau : une file pour les tâches à faire (`task_queue`) et une file pour les résultats (`result_queue`).
- **Le Boss** (`Boss`) : il se connecte au Manager, génère des tâches (objets `Task`) et les dépose dans `task_queue`. Il attend ensuite de récupérer les tâches terminées dans `result_queue`.
- **Les Minions** (`Minion`) : ce sont les travailleurs. Chacun se connecte au Manager, prend une tâche dans `task_queue`, lance le calcul avec `task.work()`, puis remet la tâche résolue dans `result_queue`.

La classe `Task` représente un problème mathématique simple : résoudre un système linéaire avec NumPy et mesurer le temps du calcul.

### Organisation du dossier `src/`

- `src/task.py` : définit la classe `Task`, sa méthode `work()` et la gestion JSON.
- `src/queue_manager.py` : définit `QueueManager` (basé sur `BaseManager`) qui héberge et partage les deux files.
- `src/queue_client.py` : définit `QueueClient`, la classe de base utilisée par le Boss et les Minions pour se connecter au Manager.
- `src/boss.py` : définit `Boss`, qui hérite de `QueueClient`, envoie les tâches et récupère les résultats.
- `src/minion.py` : définit `Minion`, qui hérite de `QueueClient`, récupère les tâches une par une et les résout en boucle.
- `src/proxy.py` : fait le lien en HTTP (port 8000) entre les files du Manager et le Minion en C++.

### Lancer le projet

Ouvre plusieurs terminaux à la racine du projet et lance les commandes dans cet ordre :

1. Lancer le manager :

```bash
python -m src.queue_manager
```

2. Lancer un ou plusieurs minions (dans d'autres terminaux) :

```bash
python -m src.minion
```

3. Lancer le boss pour envoyer les tâches et afficher les temps de calcul :

```bash
python -m src.boss
```

### Preuve d'exécution du TP 2

![Exécution TP 2](screen/ScreenTP2.png)

## TP 3 - Sérialisation JSON

Le but du TP 3 est de pouvoir échanger des tâches en texte brut (JSON), pour préparer l'interopérabilité avec du C++.

Trois méthodes ont été ajoutées dans `src/task.py` :

- `to_json()` : transforme l'objet `Task` et ses matrices NumPy en texte JSON.
- `from_json()` : recrée une `Task` à partir de ce texte JSON.
- `__eq__()` : permet de comparer deux tâches avec `==`.

### Lancer les tests du TP 3

Pour lancer les tests unitaires du TP 3 :

```bash
uv run python -m unittest test_task.py -v
```

## TP 4 - Client C++ et Proxy HTTP

Le but du TP 4 est de faire calculer les tâches par un Minion écrit en C++ (plus rapide que Python), en passant par un proxy HTTP.

La chaîne complète fonctionne dans cet ordre :

`Boss -> Manager -> Proxy -> Minion C++ -> Proxy -> Manager -> Boss`

- Le **Boss** envoie les tâches au **Manager**.
- Le **Proxy** (`src/proxy.py`) récupère une tâche dans `task_queue` et la donne en JSON au Minion C++ sur une requête `GET`.
- Le **Minion C++** (`low_level.cpp`) résout le système linéaire avec la bibliothèque **Eigen** puis renvoie le résultat en JSON au Proxy avec une requête `POST` (via **cpr** et **nlohmann/json**).
- Le **Proxy** remet la tâche terminée dans `result_queue`, puis le **Boss** récupère le résultat.

### Compiler le client C++

À la racine du projet, configure puis compile avec CMake :

- **Linux / macOS** :

```bash
cmake -B build -S .
cmake --build build
```

- **Windows (MinGW / WinLibs + Ninja)** :

```powershell
cmake -B build -S . -G Ninja
cmake --build build
```

### Lancer la chaîne complète (4 terminaux)

Lance les 4 programmes dans cet ordre :

1. Lancer le manager :

```bash
python -m src.queue_manager
```

2. Lancer le proxy HTTP :

```bash
python -m src.proxy
```

3. Lancer le minion C++ :

```bash
# Linux / macOS
./build/low_level
```

```powershell
# Windows
.\build\low_level.exe
```

4. Lancer le boss :

```bash
python -m src.boss
```

## Lancer tous les tests

### 1. Tests unitaires Python (`test_task.py` et `test_tp2.py`)

Exécute l'ensemble des tests unitaires depuis la racine du projet :

```bash
uv run python -m unittest discover -v
```

Ou sans `uv` (avec l'environnement virtuel activé) :

```bash
python -m unittest discover -v
```

Pour lancer un fichier de test en particulier :

```bash
uv run python -m unittest test_task.py -v
uv run python -m unittest test_tp2.py -v
```

### 2. Test de compilation du client C++

Vérifie que le client C++ compile sans erreur :

```bash
# Linux / macOS
cmake -B build -S .
cmake --build build
```

```powershell
# Windows (WinLibs / MinGW + Ninja)
cmake -B build -S . -G Ninja
cmake --build build
```

Une fois compilé, lance `.\build\low_level.exe` (Windows) ou `./build/low_level` (Linux/macOS) dans le cadre de la chaîne complète (`Manager -> Proxy -> Minion C++ -> Boss`) pour vérifier l'exécution de bout en bout.
