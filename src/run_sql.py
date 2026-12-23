"""Run a SQL file against data/loans.duckdb and print every result.

Examples:
    python src/run_sql.py sql/02_data_quality.sql
    python src/run_sql.py --write sql/03_clean_loans.sql

The database is opened read-only, so a query cannot change the data.
Add --write only for files that build tables.
"""
import sys

import duckdb
import pandas as pd

from load_data import DATA

pd.set_option("display.max_rows", None)
pd.set_option("display.max_columns", None)
pd.set_option("display.max_colwidth", None)
pd.set_option("display.width", None)


def main():
    arguments = sys.argv[1:]
    can_write = "--write" in arguments
    files = [a for a in arguments if a != "--write"]
    if len(files) != 1:
        sys.exit("Usage: python src/run_sql.py [--write] <file.sql>")
    with open(files[0], encoding="utf-8") as file:
        sql = file.read()

    with duckdb.connect(str(DATA / "loans.duckdb"), read_only=not can_write) as con:
        for statement in con.extract_statements(sql):
            result = con.execute(statement.query)
            if statement.type == duckdb.StatementType.SELECT:
                print(result.df().to_string(index=False), end="\n\n")


if __name__ == "__main__":
    main()
