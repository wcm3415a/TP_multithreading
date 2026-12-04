# TP - Multiprocessing en Python

## Organisation du dossier `src/tp_multithreading/`

- `src/tp_multithreading/task.py` : classe `Task` (`work()`, `to_json()`, `from_json()`, `__eq__()`).
- `src/tp_multithreading/queue_manager.py` : classe `QueueManager` (hérite de `BaseManager`) qui partage `task_queue` et `result_queue`.
- `src/tp_multithreading/queue_client.py` : classe `QueueClient` pour se connecter au `QueueManager`.
- `src/tp_multithreading/boss.py` : classe `Boss` (hérite de `QueueClient`) qui envoie les tâches et récupère les résultats.
- `src/tp_multithreading/minion.py` : classe `Minion` (hérite de `QueueClient`) qui résout les tâches en boucle.
- `src/tp_multithreading/proxy.py` : serveur HTTP (port 8000) faisant le lien entre le `QueueManager` et le client C++.
- `src/tp_multithreading/test_task.py` : tests unitaires de `Task` (résolution et sérialisation JSON).
- `low_level.cpp` et `CMakeLists.txt` : client C++ (Eigen, cpr, nlohmann/json).

## TP 2 - Architecture Boss / Minions

Ouvre plusieurs terminaux à la racine du projet et lance les commandes dans cet ordre :

1. Lancer le manager :

```bash
uv run python -m tp_multithreading.queue_manager
```

2. Lancer un ou plusieurs minions :

```bash
uv run python -m tp_multithreading.minion
```

3. Lancer le boss :

```bash
uv run python -m tp_multithreading.boss
```

### Preuve d'exécution du TP 2

![Exécution TP 2](screen/ScreenTP2.png)

## TP 3 - Sérialisation JSON

Dans `src/tp_multithreading/task.py`, trois méthodes ont été ajoutées :

- `to_json(self) -> str` : convertit la tâche en chaîne JSON.
- `from_json(text: str) -> "Task"` : reconstruit une `Task` à partir d'une chaîne JSON.
- `__eq__(self, other: "Task") -> bool` : compare deux `Task` (avec `np.allclose` pour les tableaux NumPy).

Lancer les tests unitaires :

```bash
uv run python -m unittest discover -s src -v
```

## TP 4 - Client C++ et Proxy HTTP

Chaîne complète : `Boss -> Manager -> Proxy -> Minion C++ -> Proxy -> Manager -> Boss`

### Compiler le client C++

- **Linux / macOS** :

```bash
cmake -B build -S .
cmake --build build
```

- **Windows (MinGW + Ninja)** :

```powershell
cmake -B build -S . -G Ninja
cmake --build build
```

### Lancer la chaîne complète (4 terminaux)

1. Manager :

```bash
uv run python -m tp_multithreading.queue_manager
```

2. Proxy HTTP :

```bash
uv run python -m tp_multithreading.proxy
```

3. Minion C++ :

```bash
# Linux / macOS
./build/low_level
```

```powershell
# Windows
.\build\low_level.exe
```

4. Boss :

```bash
uv run python -m tp_multithreading.boss
```

### Preuve d'exécution du TP 4

![Exécution TP 4](screen/ScreenTP4.png)
