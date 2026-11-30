from .queue_client import QueueClient
from .task import Task


class Boss(QueueClient):
    def run(self, n_tasks=10, size=None):
        for i in range(n_tasks):
            print(f"[Boss] Envoi de la tâche {i}")
            self.task_queue.put(Task(identifier=i, size=size))

        results = []
        for _ in range(n_tasks):
            task = self.result_queue.get()
            print(
                f"[Boss] Résultat reçu pour la tâche {task.identifier} ({task.time:.3f}s)"
            )
            results.append(task)
        return results


if __name__ == "__main__":
    boss = Boss()
    boss.run()
