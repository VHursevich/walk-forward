"""Paired circular moving-block bootstrap over the evaluated calendar."""

from random import Random
from math import ceil


def difference(rows, baseline="mean4", block=14, repetitions=2000, seed=91):
    if not rows or not 1 <= block <= len(rows) or repetitions < 100:
        raise ValueError("invalid bootstrap settings")
    pairs = [
        (abs(r["ridge"] - r["actual"]) - abs(r[baseline] - r["actual"]), r["actual"])
        for r in rows
    ]

    def statistic(batch):
        total = sum(y for diff, y in batch)
        if not total:
            raise ValueError("zero total volume")
        return 100 * sum(v for v, y in batch) / total

    rng = Random(seed)
    n = len(rows)
    doubled = pairs + pairs
    values = []
    for _ in range(repetitions):
        batch = []
        for _ in range(ceil(n / block)):
            start = rng.randrange(n)
            batch.extend(doubled[start : start + block])
        values.append(statistic(batch[:n]))
    values.sort()
    return dict(
        delta_pp=statistic(pairs),
        lower=values[int(0.025 * repetitions)],
        upper=values[int(0.975 * repetitions) - 1],
    )


if __name__ == "__main__":
    from .replay import replay

    for lead, rows in replay().items():
        for block in (7, 14, 28):
            print(lead, block, difference(rows, block=block))
