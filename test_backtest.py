from datetime import date, timedelta
from tempfile import TemporaryDirectory
from pathlib import Path
import unittest
from backtest.engine import simulate, summarize, measure, radius
from backtest.files import reference, panel
from backtest.methods import seasonal, intermittent, persistence, damped


def history(values):
    return {
        "one": [(date(2025, 1, 1) + timedelta(days=i), y) for i, y in enumerate(values)]
    }


class Replay(unittest.TestCase):
    def setUp(self):
        self.options = dict(train=7, horizon=4, gap=2, step=1, period=3)
        self.data = history(range(40))

    def test_alignment(self):
        result = list(simulate(self.data, **self.options, methods={"s": seasonal}))
        self.assertEqual([r["prediction"] for r in result[:4]], [6, 4, 5, 6])
        self.assertEqual([r["lead"] for r in result[:4]], [3, 4, 5, 6])

    def test_unknown_future_does_not_change_intervals(self):
        baseline = list(simulate(self.data, **self.options))
        mutated = list(simulate(history(list(range(23)) + [999] * 17), **self.options))
        for a, b in zip(baseline, mutated, strict=True):
            if a["cutoff"] <= date(2025, 1, 23):
                self.assertEqual(
                    [a[x] for x in ("low", "high", "prediction")],
                    [b[x] for x in ("low", "high", "prediction")],
                )

    def test_overlapping_horizons(self):
        output = list(
            simulate(self.data, **self.options, methods={"last": persistence})
        )
        lead6 = [x for x in output if x["lead"] == 6]
        self.assertTrue(all(x["low"] is None for x in lead6[:9]))
        self.assertIsNotNone(lead6[9]["low"])

    def test_external_must_match(self):
        actual = list(simulate(self.data, **self.options))
        keys = {(r["series"], r["cutoff"], r["day"]): r["actual"] for r in actual}
        results = list(simulate(self.data, **self.options, external=keys))
        self.assertEqual(
            measure([r for r in results if r["model"] == "external"])["mae"], 0
        )
        keys.popitem()
        with self.assertRaises(ValueError):
            list(simulate(self.data, **self.options, external=keys))

    def test_extra_keys(self):
        cfg = dict(train=7, horizon=4, period=3)
        data = history(range(11))
        extra = {
            (r["series"], r["cutoff"], r["day"]): 10 for r in simulate(data, **cfg)
        }
        extra["other", 0, 1] = 12
        with self.assertRaisesRegex(ValueError, "extra"):
            list(simulate(data, **cfg, external=extra))

    def test_zero(self):
        data = history([0] * 20)
        for row in summarize(list(simulate(data, **self.options))):
            self.assertIsNone(row["wape"])
            self.assertEqual(row["mae"], 0)

    def test_methods(self):
        self.assertEqual(intermittent([0, 2, 0, 2], 2, 2), [0.925, 0.925])
        self.assertEqual(damped([1, 4, 1, 4], 5, 2), [1, 4, 1, 4, 1])

    def test_tail_order_statistic(self):
        self.assertIsNone(radius([1, 2], 0.9))
        self.assertEqual(radius([3, 5, 1, 2], 0.8), 5)

    def test_bad_files(self):
        with TemporaryDirectory() as d:
            f = Path(d) / "input"
            f.write_text("series,day,actual\na,2025-01-01,2\na,2025-01-03,4\n")
            with self.assertRaises(ValueError):
                panel(f)
            f.write_text("series,cutoff,day,prediction\na,2025-01-01,2025-01-01,5\n")
            with self.assertRaises(ValueError):
                reference(f)

    def test_fixture(self):
        rows = list(simulate(panel("sample/orders.csv"), train=28, horizon=7, gap=2))
        s = measure([x for x in rows if x["model"] == "seasonal"])
        self.assertEqual((s["n"], s["intervals"]), (399, 309))
        self.assertAlmostEqual(s["wape"], 0.19809322)


class Quantile(unittest.TestCase):
    def test_exact_decimal_rank(self):
        self.assertEqual(radius(range(1, 100), 0.55), 55)
