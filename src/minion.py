from .queue_client import QueueClient


class Minion(QueueClient):
    def run(self):
        while True:
            print("[Minion] En attente d'une tâche...")
            task = self.task_queue.get()
            print(f"[Minion] Traitement de la tâche {task.identifier}...")
            task.work()
            print(
                f"[Minion] Tâche {task.identifier} terminée ({task.time:.3f}s), envoi du résultat"
            )
            self.result_queue.put(task)


if __name__ == "__main__":
    minion = Minion()
    minion.run()
