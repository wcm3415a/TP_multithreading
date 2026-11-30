from .queue_client import QueueClient


class Minion(QueueClient):
    def run(self):
        while True:
            task = self.task_queue.get()
            task.work()
            self.result_queue.put(task)


if __name__ == "__main__":
    minion = Minion()
    minion.run()
