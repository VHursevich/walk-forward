from collections import defaultdict
from datetime import date
import csv, math


def rows(path, header):
    with open(path, encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, None) != header.split():
            raise ValueError(f"{path}: expected {header}")
        for row in reader:
            if len(row) != len(header.split()) or any(not v.strip() for v in row):
                raise ValueError(f"invalid record at {reader.line_num}")
            value = float(row[-1])
            if not math.isfinite(value) or value < 0:
                raise ValueError(f"invalid value at {reader.line_num}")
            yield row[0], *(date.fromisoformat(d) for d in row[1:-1]), value


def panel(path):
    result = defaultdict(dict)
    for series, day, y in rows(path, "series day actual"):
        if day in result[series]:
            raise ValueError(f"duplicate date for {series}")
        result[series][day] = y
    if not result:
        raise ValueError("empty input")
    for key, data in result.items():
        if (max(data) - min(data)).days + 1 != len(data):
            raise ValueError(f"missing day for {key}")
    return {key: sorted(data.items()) for key, data in sorted(result.items())}


def reference(path):
    result = {}
    for series, cutoff, day, y in rows(path, "series cutoff day prediction"):
        key = (series, cutoff, day)
        if key in result or day <= cutoff:
            raise ValueError(f"duplicate or nonfuture target {key}")
        result[key] = y
    return result
