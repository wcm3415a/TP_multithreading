# TP 2 - Multiprocessing en Python

Ce projet met en place une architecture simple pour répartir des calculs entre plusieurs processus en Python, avec le module `multiprocessing`.

## Fonctionnement général

Le projet suit une architecture client-serveur avec trois rôles :

- **Le Manager** (`QueueManager`) : c'est le serveur central. Il crée et partage deux files d'attente sur le réseau : une file pour les tâches à faire (`task_queue`) et une file pour les résultats (`result_queue`).
- **Le Boss** (`Boss`) : il se connecte au Manager, génère des tâches (objets `Task`) et les dépose dans `task_queue`. Il attend ensuite de récupérer les tâches terminées dans `result_queue`.
- **Les Minions** (`Minion`) : ce sont les travailleurs. Chacun se connecte au Manager, prend une tâche dans `task_queue`, lance le calcul avec `task.work()`, puis remet la tâche résolue dans `result_queue`.

La classe `Task` représente un problème mathématique simple : résoudre un système linéaire avec NumPy et mesurer le temps du calcul.

## Organisation du dossier `src/`

- `src/task.py` : définit la classe `Task` et sa méthode `work()`.
- `src/queue_manager.py` : définit `QueueManager` (basé sur `BaseManager`) qui héberge et partage les deux files.
- `src/queue_client.py` : définit `QueueClient`, la classe de base utilisée par le Boss et les Minions pour se connecter au Manager.
- `src/boss.py` : définit `Boss`, qui hérite de `QueueClient`, envoie les tâches et récupère les résultats.
- `src/minion.py` : définit `Minion`, qui hérite de `QueueClient`, récupère les tâches une par une et les résout en boucle.

## Lancer le projet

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

## Lancer les tests

Pour vérifier que tout fonctionne, exécute les tests unitaires à la racine du projet :

```bash
python -m unittest
```
