"""Generate a static, inspectable forecast archive without client dependencies."""

from pathlib import Path
import json
from .replay import replay


def generate():
    data = replay()
    columns = [
        "day",
        "cutoff",
        "trained",
        "actual",
        "ridge",
        "mean4",
        "weekly",
        "low",
        "high",
    ]
    records = {
        str(lead): [
            [str(r[k]) if k in ("day", "cutoff") else int(r[k]) for k in columns]
            for r in rows
        ]
        for lead, rows in data.items()
    }
    source = json.dumps(dict(columns=columns, records=records), separators=(",", ":"))
    return (
        Path(__file__)
        .with_name("archive.html")
        .read_text()
        .replace("__ARCHIVE__", source)
    )


if __name__ == "__main__":
    print(generate(), end="")
