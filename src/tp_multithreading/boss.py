from .queue_client import QueueClient
from .task import Task


class Boss(QueueClient):
    def run(self, n_tasks=10):
        for i in range(n_tasks):
            print(f"Boss: envoi tache {i}")
            self.task_queue.put(Task(identifier=i))

        for _ in range(n_tasks):
            task = self.result_queue.get()
            print(f"Boss: resultat tache {task.identifier} ({task.time:.3f}s)")


if __name__ == "__main__":
    boss = Boss()
    boss.run()
