# TP - Multiprocessing en Python

Ce dépôt regroupe les différents TP autour du multiprocessing en Python : on commence par répartir des résolutions de systèmes linéaires (`Ax = b`) entre plusieurs processus Python, puis on ajoute une couche JSON/HTTP pour faire exécuter ces mêmes calculs par un client écrit en C++ avec Eigen.

## Aperçu du projet

Tout le code Python se trouve dans `src/tp_multithreading/` :

- `task.py` : définit une tâche de calcul (`Task`) avec sa résolution NumPy et sa sérialisation JSON.
- `queue_manager.py` et `queue_client.py` : mettent en place le serveur de files partagées (`task_queue` et `result_queue`) et le client qui s'y connecte.
- `boss.py` et `minion.py` : le producteur qui distribue les tâches et les travailleurs Python qui les résolvent.
- `proxy.py` : un petit serveur HTTP qui sert de passerelle entre les files Python et le client C++.
- `test_task.py` : les tests unitaires de la classe `Task`.

À la racine, `low_level.cpp` et `CMakeLists.txt` contiennent le client C++ (compilé avec Eigen, `cpr` et `nlohmann/json`).

---

## TP 2 - Architecture Boss / Minions

Dans cette partie, on sépare l'envoi des calculs et leur exécution dans des processus distincts. Il faut ouvrir trois terminaux PowerShell à la racine du projet et lancer les scripts dans cet ordre :

1. **Démarrer le `QueueManager`** (`queue_manager.py`) : il crée et expose sur `localhost:50000` les deux files partagées (celle des tâches à faire et celle des résultats).

```powershell
uv run python -m tp_multithreading.queue_manager
```

2. **Lancer un ou plusieurs `Minions`** (`minion.py`) : chaque minion se connecte au manager, attend une tâche dans la file, résout le système linéaire et renvoie la tâche terminée dans la file des résultats.

```powershell
uv run python -m tp_multithreading.minion
```

3. **Lancer le `Boss`** (`boss.py`) : il génère 10 tâches, les dépose dans la file de travail, puis affiche le temps de calcul de chaque résultat au fur et à mesure qu'ils reviennent.

```powershell
uv run python -m tp_multithreading.boss
```

### Résultat du TP 2

![Exécution TP 2](screen/ScreenTP2.png)

---

## TP 3 - Sérialisation JSON et tests unitaires

Pour pouvoir échanger des tâches avec un autre langage que Python, trois méthodes ont été ajoutées à `Task` dans `src/tp_multithreading/task.py` :

- `to_json()` : transforme la tâche (matrices, vecteurs, identifiant et temps) en chaîne JSON.
- `from_json(text)` : reconstruit un objet `Task` à partir de cette chaîne JSON.
- `__eq__(other)` : compare deux tâches en utilisant `np.allclose` pour les tableaux NumPy.

On vérifie que la résolution et l'aller-retour JSON fonctionnent bien en lançant la suite de tests (`test_task.py`) :

```powershell
uv run python -m unittest discover -s src -v
```

---

## TP 4 - Client C++ et Proxy HTTP

L'objectif final est de remplacer le minion Python par un exécutable C++ (`low_level.cpp`) capable de résoudre les mêmes matrices via Eigen. La chaîne complète devient :

`Boss -> QueueManager -> Proxy HTTP -> Minion C++ -> Proxy HTTP -> QueueManager -> Boss`

### Compiler le client C++

Sous Windows (avec CMake, MinGW et Ninja), on configure puis on compile le projet depuis la racine :

```powershell
cmake -B build -S . -G Ninja
cmake --build build
```

### Lancer la chaîne complète

On ouvre quatre terminaux PowerShell à la racine du projet, dans cet ordre :

1. **Le `QueueManager`** (`queue_manager.py`) : lance le serveur de files partagées sur le port `50000`.

```powershell
uv run python -m tp_multithreading.queue_manager
```

2. **Le `Proxy` HTTP** (`proxy.py`) : démarre un serveur HTTP sur le port `8000`. Sur un `GET`, il pioche une tâche dans le manager et la renvoie en JSON ; sur un `POST`, il décode le résultat JSON et le remet dans la file des résultats.

```powershell
uv run python -m tp_multithreading.proxy
```

3. **Le minion C++** (`low_level.exe`) : interroge le proxy en boucle (`GET`), résout `Ax = b` avec Eigen, puis renvoie le JSON complété (`POST`).

```powershell
.\build\low_level.exe
```

4. **Le `Boss`** (`boss.py`) : envoie les 10 tâches dans le manager et récupère les résultats calculés par le programme C++.

```powershell
uv run python -m tp_multithreading.boss
```

### Résultat du TP 4 et conclusion

![Exécution TP 4](screen/ScreenTP4.png)

Sur cette dernière capture, on observe toute la chaîne qui tourne en temps réel dans les quatre terminaux :

- **En haut à gauche (`QueueManager`)** : le serveur de files écoute sur `localhost:50000` et sert de point central entre le Boss et le Proxy.
- **En haut à droite (`Boss`)** : le Boss envoie les 10 tâches (numérotées de `0` à `9`) puis affiche chaque résultat reçu avec son temps de calcul (de `0.012s` pour les petites matrices jusqu'à `0.250s` pour la tâche 7).
- **En bas à droite (`Proxy HTTP`)** : on voit l'alternance régulière des requêtes `GET / HTTP/1.1 200` (envoi d'une tâche en JSON vers le client C++) et `POST / HTTP/1.1 200` (réception de la tâche résolue et renvoi dans le `QueueManager`).
- **En bas à gauche (`Minion C++`)** : `low_level.exe` récupère chaque tâche une par une (par exemple la tâche 0 de taille `1019` en `0.034s`, ou la tâche 7 de taille `2925` en `0.250s`), la résout avec Eigen, renvoie le résultat au Proxy, puis se remet en attente de la tâche suivante.

Les temps affichés côté C++ correspondent exactement à ceux reçus côté Python par le Boss, ce qui confirme que l'ensemble de la communication Python ↔ HTTP/JSON ↔ C++ fonctionne de bout en bout.
