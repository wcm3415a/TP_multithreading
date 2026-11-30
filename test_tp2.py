import unittest
from multiprocessing import Process

from numpy.testing import assert_allclose

from src.boss import Boss
from src.minion import Minion
from src.queue_client import QueueClient
from src.queue_manager import QueueManager


def run_minion(address, authkey):
    minion = Minion(address=address, authkey=authkey)
    minion.run()


class TestTP2(unittest.TestCase):
    def setUp(self):
        self.authkey = b"secret"
        self.manager = QueueManager(address=("127.0.0.1", 0), authkey=self.authkey)
        self.manager.start()

    def tearDown(self):
        self.manager.shutdown()

    def test_queue_client(self):
        client_a = QueueClient(address=self.manager.address, authkey=self.authkey)
        client_b = QueueClient(address=self.manager.address, authkey=self.authkey)

        client_a.task_queue.put("test")
        self.assertEqual(client_b.task_queue.get(timeout=2), "test")

        client_b.result_queue.put("ok")
        self.assertEqual(client_a.result_queue.get(timeout=2), "ok")

    def test_boss_and_minion(self):
        worker = Process(
            target=run_minion,
            args=(self.manager.address, self.authkey),
            daemon=True,
        )
        worker.start()

        try:
            boss = Boss(address=self.manager.address, authkey=self.authkey)
            results = boss.run(n_tasks=4, size=50)

            self.assertEqual(len(results), 4)
            for task in results:
                self.assertGreater(task.time, 0)
                assert_allclose(task.a @ task.x, task.b)
        finally:
            worker.terminate()
            worker.join(timeout=2)


if __name__ == "__main__":
    unittest.main()
