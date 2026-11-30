from .queue_client import QueueClient
from .task import Task


class Boss(QueueClient):
    def run(self, n_tasks=10, size=None):
        for i in range(n_tasks):
            self.task_queue.put(Task(identifier=i, size=size))

        results = []
        for _ in range(n_tasks):
            results.append(self.result_queue.get())
        return results


if __name__ == "__main__":
    boss = Boss()
    for task in boss.run():
        print(task.identifier, task.time)
