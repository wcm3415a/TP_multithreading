import unittest

from numpy.testing import assert_allclose

from tp_multithreading.task import Task


class TestTask(unittest.TestCase):
    def test_resolution(self):
        t = Task()
        t.work()
        assert_allclose(t.a @ t.x, t.b)

    def test_json(self):
        a = Task()
        txt = a.to_json()
        b = Task.from_json(txt)
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
