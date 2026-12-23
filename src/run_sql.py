"""Run a SQL file against data/loans.duckdb and print every result.

Example:  python src/run_sql.py sql/02_data_quality.sql

The database is opened read-only, so a query cannot change the data.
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
    if len(sys.argv) != 2:
        sys.exit("Usage: python src/run_sql.py <file.sql>")
    with open(sys.argv[1], encoding="utf-8") as file:
        sql = file.read()

    with duckdb.connect(str(DATA / "loans.duckdb"), read_only=True) as con:
        for statement in con.extract_statements(sql):
            result = con.execute(statement.query)
            if statement.type == duckdb.StatementType.SELECT:
                print(result.df().to_string(index=False), end="\n\n")


if __name__ == "__main__":
    main()
