import csv
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def load_csv(name):
    path = DATA_DIR / name
    if not path.is_file():
        raise FileNotFoundError(f"Missing scenario CSV: {path}")

    with path.open("r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError(f"CSV has no header: {path}")
        rows = list(reader)
        if not rows:
            raise ValueError(f"CSV has no scenario rows: {path}")
        return reader.fieldnames, rows
