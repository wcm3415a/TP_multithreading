from .queue_client import QueueClient


class Minion(QueueClient):
    def run(self):
        while True:
            print("[Minion] En attente d'une tache...")
            task = self.task_queue.get()
            print(f"[Minion] Traitement de la tache {task.identifier}...")
            task.work()
            print(
                f"[Minion] Tache {task.identifier} terminee ({task.time:.3f}s), envoi du resultat"
            )
            self.result_queue.put(task)


if __name__ == "__main__":
    minion = Minion()
    minion.run()
