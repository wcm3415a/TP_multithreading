from multiprocessing.managers import BaseManager
from queue import Queue

task_queue = Queue()
result_queue = Queue()


def get_task_queue():
    return task_queue


def get_result_queue():
    return result_queue


class QueueManager(BaseManager):
    def __init__(self, address=("localhost", 50000), authkey=b"secret"):
        super().__init__(address=address, authkey=authkey)
        self.task_queue = task_queue
        self.result_queue = result_queue


QueueManager.register("get_task_queue", callable=get_task_queue)
QueueManager.register("get_result_queue", callable=get_result_queue)


if __name__ == "__main__":
    manager = QueueManager()
    server = manager.get_server()
    print(
        f"[QueueManager] Serveur demarre sur {manager.address}, en attente de connexions..."
    )
    server.serve_forever()
