from datetime import date
import unittest
from pathlib import Path
from bikes.ridge import solve, Ridge
from bikes.replay import issue, metrics, predictions, replay
from bikes.uncertainty import difference
from bikes.page import generate
from backtest.files import panel


class Bikes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = replay()
        cls.history = panel("bikes/daily.csv")["capital"]

    def test_linear_system(self):
        a, b = solve([[4.0, 1.0], [1.0, 2.0]], [9.0, 4.0])
        self.assertAlmostEqual(a, 2.0)
        self.assertAlmostEqual(b, 1.0)

    def test_intercept(self):
        r = Ridge(2, 50)
        for x in range(6):
            r.observe([1, x], 20)
        self.assertAlmostEqual(r.predict([1, 100]), 20.0)

    def test_dates(self):
        a, b = self.rows.values()
        self.assertEqual(len(a), 366)
        for x, y in zip(a, b, strict=True):
            self.assertEqual(x["day"], y["day"])
            self.assertEqual((x["day"] - x["cutoff"]).days, 1)
            self.assertEqual((y["day"] - y["cutoff"]).days, 7)
            self.assertEqual(x["weekly"], y["weekly"])
            self.assertEqual(x["mean4"], y["mean4"])

    def test_poison_future(self):
        # All seven unknown days change together. Coefficients and intervals must stay fixed.
        days, values = zip(*self.history)
        cutoff = days.index(date(2012, 7, 10))
        changed = values[: cutoff + 1] + (100000.0,) * 7
        issued = list(issue(days[: len(changed)], changed, 7))[-1]
        ref = next(r for r in self.rows[7] if r["cutoff"] == days[cutoff])
        self.assertEqual(issued, {k: v for k, v in ref.items() if k != "actual"})

    def test_archive(self):
        self.assertEqual(Path("docs/index.html").read_text(), generate())
        for lead, rows in self.rows.items():
            worst = max(rows, key=lambda r: abs(r["ridge"] - r["actual"]))
            self.assertEqual((worst["day"], worst["actual"]), (date(2012, 10, 29), 22))
            self.assertEqual(worst["ridge"], 5743 if lead == 1 else 6231)

    def test_baselines(self):
        self.assertAlmostEqual(metrics(self.rows[1])["ridge"]["wape"], 0.13781777)
        self.assertAlmostEqual(metrics(self.rows[7])["mean4"]["wape"], 0.16795083)

    def test_identical_forecasts(self):
        self.assertEqual(
            set(difference(self.rows[7], "ridge", repetitions=100).values()), {0}
        )

    def test_day_one(self):
        rows = predictions(self.history[:366], 1)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0], self.rows[1][0])
