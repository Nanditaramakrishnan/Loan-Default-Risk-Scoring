"""Load the two raw Lending Club files into data/loans.duckdb.

Run from anywhere:  python src/load_data.py

Every column is loaded as text, and nothing is cleaned or removed.
Running it again replaces the two raw tables and leaves other tables alone.
"""
import csv
import gzip
import sys
from pathlib import Path

import duckdb

DATA = Path(__file__).resolve().parent.parent / "data"

FILES = {
    "raw_accepted": DATA / "raw" / "accepted_2007_to_2018Q4.csv.gz",
    "raw_rejected": DATA / "raw" / "rejected_2007_to_2018Q4.csv.gz",
}


def read_header(path):
    """Return the column names from the first line of the file."""
    with gzip.open(path, "rt", encoding="utf-8", newline="") as file:
        return next(csv.reader(file))


def load_table(con, table, path):
    # columns       = the exact column names from the header, all as text
    # auto_detect   = false: do not let DuckDB guess the layout, because a wrong
    #                 guess could hide a bad row
    # ignore_errors = false: stop at the first bad row instead of skipping it
    # null_padding  = false: a row with missing columns counts as a bad row
    columns = {name: "VARCHAR" for name in read_header(path)}
    con.execute(f"""
        CREATE OR REPLACE TABLE {table} AS
        SELECT *
        FROM read_csv('{path}',
                      header = true, delim = ',', quote = '"', escape = '"',
                      columns = {columns},
                      auto_detect = false,
                      ignore_errors = false,
                      null_padding = false,
                      strict_mode = true)
    """)
    rows = con.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
    print(f"{table}: {rows:,} rows, {len(columns)} columns", flush=True)


def main():
    for path in FILES.values():
        if not path.exists():
            sys.exit(f"Missing file: {path}\nSee README.md for where to get it.")

    with duckdb.connect(str(DATA / "loans.duckdb")) as con:
        for table, path in FILES.items():
            try:
                load_table(con, table, path)
            except duckdb.Error as error:
                sys.exit(f"STOPPED: could not load {path.name}\n{error}")


if __name__ == "__main__":
    main()
