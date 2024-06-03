from .files import panel, reference
from .engine import simulate, summarize
import csv, argparse, json
from pathlib import Path


def write(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    p = argparse.ArgumentParser(
        description="Rolling evaluation for nonnegative daily series"
    )
    p.add_argument("input", type=Path)
    p.add_argument(
        "output", type=Path, help="new directory for forecasts and summaries"
    )
    for param, default in dict(train=28, horizon=7, step=None, gap=0, period=7).items():
        p.add_argument("--" + param, type=int, default=default)
    p.add_argument("--external", type=Path)
    p.add_argument("--level", type=float, default=0.8)
    p.add_argument("--rolling", action="store_true")
    args = vars(p.parse_args())
    try:
        data = panel(args.pop("input"))
        dest = args.pop("output")
        if args["external"] is not None:
            args["external"] = reference(args["external"])
        forecasts = list(simulate(data, **args))
        scores = summarize(forecasts)
        dest.mkdir(parents=True)
        write(dest / "forecasts.csv", forecasts)
        write(dest / "metrics.csv", scores)
        for row in scores:
            if row["axis"] == "all":
                print(json.dumps(row))
    except (ValueError, OSError, csv.Error) as e:
        p.error(str(e))


if __name__ == "__main__":
    main()
