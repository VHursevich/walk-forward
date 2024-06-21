from fractions import Fraction
from collections import defaultdict
from math import ceil
from statistics import mean
from windows import splits
from .methods import METHODS


def radius(errors, level):
    """Finite-sample order statistic of strictly available past errors."""
    k = ceil((len(errors) + 1) * Fraction(str(level)))
    return sorted(errors)[k - 1] if 0 < k <= len(errors) else None


def simulate(
    data,
    *,
    train,
    horizon,
    gap=0,
    step=None,
    period=7,
    rolling=False,
    level=0.8,
    external=None,
    methods=None,
):
    if not 0 < level < 1 or period < 1:
        raise ValueError("invalid level or period")
    used = set()
    for series, history in data.items():
        days, values = zip(*history)
        if train + gap + horizon > len(days):
            raise ValueError(f"no complete window for {series}")
        errors = defaultdict(list)
        for left, right in splits(
            len(values), train, horizon, gap=gap, step=step, expanding=not rolling
        ):
            cutoff = days[left[-1]]
            train_y = values[left.start : left.stop]
            predictions = {
                name: method(train_y, horizon + gap, period)[gap:]
                for name, method in (methods or METHODS).items()
            }
            if external is not None:
                forecasts = []
                for i in right:
                    key = (series, cutoff, days[i])
                    if key not in external:
                        raise ValueError(f"missing external forecast for {key}")
                    used.add(key)
                    forecasts.append(external[key])
                predictions["external"] = forecasts
            for name, forecasts in predictions.items():
                for index, pred in zip(right, forecasts, strict=True):
                    lead = index - left[-1]
                    available = errors[name, lead]
                    # Overlapping folds may have targets still in the future at this cutoff.
                    width = radius([v for d, v in available if d <= cutoff], level)
                    actual = values[index]
                    yield dict(
                        series=series,
                        cutoff=cutoff,
                        day=days[index],
                        lead=lead,
                        model=name,
                        actual=actual,
                        prediction=pred,
                        low=max(0, pred - width) if width is not None else None,
                        high=pred + width if width is not None else None,
                    )
                    available.append((days[index], abs(actual - pred)))
    if external is not None and len(used) != len(external):
        raise ValueError("external file contains extra rows")


def measure(records):
    errors = [r["prediction"] - r["actual"] for r in records]
    truth = sum(r["actual"] for r in records)
    total = sum(map(abs, errors))
    bands = [r for r in records if r["low"] is not None]
    return dict(
        n=len(errors),
        mae=total / len(errors),
        wape=total / truth if truth else None,
        bias=mean(errors),
        intervals=len(bands),
        coverage=mean(int(r["low"] <= r["actual"] <= r["high"]) for r in bands)
        if bands
        else None,
        width=mean(r["high"] - r["low"] for r in bands) if bands else None,
    )


def summarize(records):
    groups = defaultdict(list)
    for r in records:
        for axis, label in [
            ("all", "all"),
            ("lead", r["lead"]),
            ("series", r["series"]),
        ]:
            groups[axis, label, r["model"]].append(r)
    return [
        dict(axis=a, group=g, model=m, **measure(rs))
        for (a, g, m), rs in sorted(groups.items())
    ]
