from multiprocessing.managers import BaseManager
from queue import Queue

task_queue = Queue()
result_queue = Queue()


def get_task_queue():
    return task_queue


def get_result_queue():
    return result_queue


class QueueManager(BaseManager):
    pass


QueueManager.register("get_task_queue", callable=get_task_queue)
QueueManager.register("get_result_queue", callable=get_result_queue)


if __name__ == "__main__":
    manager = QueueManager(address=("localhost", 50000), authkey=b"secret")
    server = manager.get_server()
    print("QueueManager demarre sur localhost:50000")
    server.serve_forever()
