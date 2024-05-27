import unittest
from windows import splits, origins


class Folds(unittest.TestCase):
    def test_rolling(self):
        for n in range(10, 100):
            for a, b in splits(n, 5, 4, gap=2, expanding=False):
                self.assertEqual((len(a), len(b), b.start - a.stop), (5, 4, 2))
                self.assertLess(b[-1], n)

    def test_prefix(self):
        self.assertEqual(
            list(origins(range(12), train=6, horizon=3)), [(5, 6, 8), (8, 9, 11)]
        )

    def test_reject(self):
        with self.assertRaises(ValueError):
            list(splits(21, 8, 2, step=0))
