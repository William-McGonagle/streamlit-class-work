"""Export focused dashboard aggregates from the five Track D source CSVs."""

import argparse
import csv
import sqlite3
from pathlib import Path


TABLES = ("depots", "routes", "packages", "delivery_attempts", "customers")
ROOT = Path(__file__).parent


def export(source_dir: Path, output: Path) -> None:
    connection = sqlite3.connect(":memory:")
    for table in TABLES:
        with (source_dir / f"{table}.csv").open(newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            columns = reader.fieldnames
            if not columns:
                raise ValueError(f"{table}.csv has no header")
            names = ", ".join(f'"{column}" TEXT' for column in columns)
            placeholders = ", ".join("?" for _ in columns)
            connection.execute(f'CREATE TABLE "{table}" ({names})')
            connection.executemany(
                f'INSERT INTO "{table}" VALUES ({placeholders})',
                (tuple(row[column] for column in columns) for row in reader),
            )

    query = (ROOT / "dashboard_query.sql").read_text(encoding="utf-8")
    cursor = connection.execute(query)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(column[0] for column in cursor.description)
        writer.writerows(cursor)
    connection.close()
    print(f"Wrote {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, required=True)
    parser.add_argument(
        "--output", type=Path, default=ROOT / "data" / "dashboard_metrics.csv"
    )
    args = parser.parse_args()
    export(args.source_dir, args.output)
