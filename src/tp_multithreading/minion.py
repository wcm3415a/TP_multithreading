from .queue_client import QueueClient


class Minion(QueueClient):
    def run(self):
        while True:
            task = self.task_queue.get()
            print(f"Minion: calcul tache {task.identifier}")
            task.work()
            print(f"Minion: tache {task.identifier} finie ({task.time:.3f}s)")
            self.result_queue.put(task)


if __name__ == "__main__":
    minion = Minion()
    minion.run()
