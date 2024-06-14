"""Extract only the target and day from the original UCI ZIP archive."""

import csv, hashlib, io, sys
from zipfile import ZipFile
from pathlib import Path
from datetime import date, timedelta

DIGEST = "a6bcf826782d3c0fbfdcbeead17cd0884185a0dafe8ff10cd48a874ee7ba18be"


def extract(archive):
    with ZipFile(archive) as source:
        if source.getinfo("day.csv").file_size != 57569:
            raise ValueError("unexpected file size")
        raw = source.read("day.csv")
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("day.csv differs from the reference release")
    rows = csv.DictReader(io.StringIO(raw.decode("ascii")))
    result = ["series,day,actual"]
    for i, r in enumerate(rows):
        expected = date(2011, 1, 1) + timedelta(days=i)
        if r["dteday"] != expected.isoformat():
            raise ValueError("calendar mismatch")
        result.append(f"capital,{expected},{int(r['cnt'])}")
    if len(result) != 732:
        raise ValueError("expected 731 days")
    return "\n".join(result) + "\n"


if __name__ == "__main__":
    Path(__file__).with_name("daily.csv").write_text(
        extract(sys.argv[1]), encoding="ascii"
    )
