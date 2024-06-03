"""Seeded daily orders in a fictional print studio."""

import csv, random, sys
from datetime import date, timedelta


def orders(days=168):
    r = random.Random(28)
    for i in range(days):
        day = date(2025, 9, 1) + timedelta(days=i)
        yield (
            "postcards",
            day,
            round((22 if i % 7 < 5 else 6) + i * 0.09 + r.uniform(-4, 4)),
        )
        yield "posters", day, r.randint(6, 15) if r.random() < 0.13 else 0
        yield "zines", day, r.randint(7, 12) + (10 if i >= 95 else 0)


if __name__ == "__main__":
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["series", "day", "actual"])
    w.writerows(orders())
