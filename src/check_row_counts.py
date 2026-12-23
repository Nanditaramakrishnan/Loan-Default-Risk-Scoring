"""Count the raw rows a second way, without DuckDB, then compare.

Run after load_data.py:  python src/check_row_counts.py

Uses only Python's gzip and csv modules for the counting. The two files are
counted at the same time, and the rejected file can take a few minutes.
"""
import csv
import gzip
import sys
from concurrent.futures import ProcessPoolExecutor

import duckdb

from load_data import DATA, FILES

# Row and column counts published for this dataset
PUBLISHED = {
    "raw_accepted": (2_260_701, 151),
    "raw_rejected": (27_648_741, 9),
}


def count_with_python(path):
    """Return (rows, columns, rows with the wrong number of columns)."""
    rows = wrong_width = 0
    with gzip.open(path, "rt", encoding="utf-8", newline="") as file:
        reader = csv.reader(file, strict=True)
        columns = len(next(reader))  # the header is not counted as a row
        for row in reader:
            rows += 1
            if len(row) != columns:
                wrong_width += 1
    return rows, columns, wrong_width


def main():
    with ProcessPoolExecutor(max_workers=2) as pool:
        python_counts = dict(zip(FILES, pool.map(count_with_python, FILES.values())))
    for table, (rows, columns, wrong_width) in python_counts.items():
        print(f"{table} in Python: {rows:,} rows, {columns} columns, "
              f"{wrong_width:,} rows with the wrong number of columns", flush=True)

    all_match = True
    with duckdb.connect(str(DATA / "loans.duckdb"), read_only=True) as con:
        for table, (rows, columns, wrong_width) in python_counts.items():
            db_rows = con.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
            db_columns = len(con.execute(f"DESCRIBE {table}").fetchall())
            same_as_python = (db_rows, db_columns) == (rows, columns) and wrong_width == 0
            same_as_published = (db_rows, db_columns) == PUBLISHED[table]
            print(f"{table} in DuckDB: {db_rows:,} rows, {db_columns} columns | "
                  f"matches Python: {same_as_python} | matches published: {same_as_published}")
            all_match = all_match and same_as_python and same_as_published

    if not all_match:
        sys.exit("STOPPED: the counts do not all match.")


if __name__ == "__main__":
    main()
