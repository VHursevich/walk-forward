"""Each horizon has an independent regression and a delayed feedback queue."""

from pathlib import Path
from datetime import date
from math import cos, sin, pi
from .ridge import Ridge
from backtest.files import panel
from backtest.engine import radius, measure


def features(history, target, lead):
    if not 1 <= lead <= 7 or len(history) < 28:
        raise ValueError("need 28 days and a lead from 1 to 7")
    season = 2 * pi * (target - date(2011, 1, 1)).days / 365.25
    weekday = [int(target.weekday() == j) for j in range(6)]
    lags = [history[-7 * j + lead - 1] / 1000 for j in range(1, 5)]
    return [
        1.0,
        season / (2 * pi),
        sin(season),
        cos(season),
        sin(2 * season),
        cos(2 * season),
        *weekday,
        *lags,
        history[-1] / 1000,
        sum(history[-7:]) / 7000,
        sum(history[-28:]) / 28000,
    ]


def issue(days, values, lead, penalty=3.0):
    """Emit a prediction tuple before the caller reveals the target count."""
    first = 27 + lead
    model = Ridge(19, penalty)
    examples = {}
    errors = []
    prior_predictions = {}
    for i in range(first, len(days)):
        cutoff = i - lead
        # The most recent training target and backtest error can only be from the cutoff.
        if cutoff in examples:
            model.observe(examples.pop(cutoff), values[cutoff])
        if cutoff in prior_predictions:
            errors.append(abs(prior_predictions.pop(cutoff) - values[cutoff]))
        vector = features(values[: cutoff + 1], days[i], lead)
        examples[i] = vector
        if model.count < 90:
            continue
        estimate = max(0, round(model.predict(vector)))
        prior_predictions[i] = estimate
        band = radius(errors[-90:], 0.8)
        weekly = values[i - 7]
        monthly = round(sum(values[i - j] for j in (7, 14, 21, 28)) / 4)
        yield dict(
            day=days[i],
            cutoff=days[cutoff],
            lead=lead,
            trained=model.count,
            weekly=weekly,
            mean4=monthly,
            ridge=estimate,
            low=max(0, estimate - band) if band is not None else None,
            high=estimate + band if band is not None else None,
        )


def predictions(history, lead):
    days, values = zip(*history)
    actual = dict(history)
    return [
        dict(row, actual=actual[row["day"]])
        for row in issue(days, values, lead)
        if row["day"].year == 2012
    ]


def metrics(rows):
    scores = {}
    for name in ("weekly", "mean4", "ridge"):
        data = [
            dict(
                actual=r["actual"],
                prediction=r[name],
                low=r["low"] if name == "ridge" else None,
                high=r["high"] if name == "ridge" else None,
            )
            for r in rows
        ]
        scores[name] = measure(data)
    return scores


def replay():
    rows = panel(Path(__file__).with_name("daily.csv"))["capital"]
    return {lead: predictions(rows, lead) for lead in (1, 7)}


if __name__ == "__main__":
    for lead, rows in replay().items():
        print(lead, metrics(rows))
        print(sorted(rows, key=lambda r: -abs(r["ridge"] - r["actual"]))[:2])
