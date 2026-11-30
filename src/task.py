import json
import time

import numpy as np


class Task:
    def __init__(self, identifier=0, size=None):
        self.identifier = identifier

        self.size = size or np.random.randint(300, 3_000)

        self.a = np.random.rand(self.size, self.size)
        self.b = np.random.rand(self.size)

        self.x = np.zeros(self.size)
        self.time = 0

    def work(self):
        start = time.perf_counter()
        self.x = np.linalg.solve(self.a, self.b)
        self.time = time.perf_counter() - start

    def to_json(self) -> str:
        return json.dumps(
            {
                "identifier": self.identifier,
                "size": self.size,
                "a": self.a.tolist(),
                "b": self.b.tolist(),
                "x": self.x.tolist() if self.x is not None else None,
                "time": self.time,
            }
        )

    @staticmethod
    def from_json(text: str) -> "Task":
        data = json.loads(text)
        task = Task(identifier=data["identifier"], size=data["size"])
        task.a = np.array(data["a"])
        task.b = np.array(data["b"])
        task.x = np.array(data["x"]) if data["x"] is not None else None
        task.time = data["time"]
        return task

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Task):
            return False
        if (
            self.identifier != other.identifier
            or self.size != other.size
            or self.time != other.time
        ):
            return False
        if not (np.allclose(self.a, other.a) and np.allclose(self.b, other.b)):
            return False
        if self.x is None or other.x is None:
            return self.x is other.x
        return bool(np.allclose(self.x, other.x))
