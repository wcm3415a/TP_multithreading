import unittest

from numpy.testing import assert_allclose

from src.task import Task


class TestTask(unittest.TestCase):
    def test_resolution(self):
        t = Task()

        # On lance le calcul
        t.work()

        # On verifie le resultat
        assert_allclose(t.a @ t.x, t.b)

    def test_json_serialization(self):
        a = Task()
        txt = a.to_json()
        b = Task.from_json(txt)
        self.assertEqual(a, b)

    def test_json_serialization_after_work(self):
        a = Task(size=50)
        a.work()
        txt = a.to_json()
        b = Task.from_json(txt)
        self.assertEqual(a, b)
        self.assertGreater(b.time, 0)


if __name__ == "__main__":
    unittest.main()
