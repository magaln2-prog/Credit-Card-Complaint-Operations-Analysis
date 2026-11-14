"""
Step 4: Run the SQL queries and save each result as a CSV in outputs/.

The queries live in sql/*.sql (the single source of truth). This script only
runs them and saves the results, so Excel and Tableau have files to open.

Run order:  python DataCleanUp.py  ->  python load_to_sqlite.py  ->  python export_results.py
"""

import sqlite3
from pathlib import Path

import pandas as pd

DB_FILE = Path("data/complaints.db")
OUT_DIR = Path("outputs")

# Each .sql file, and the output file name for each of its queries, in order.
EXPORTS = {
    Path("sql/analysis.sql"): [
        "monthly_complaints.csv",
        "top_issues.csv",
        "company_on_time.csv",
        "response_types.csv",
        "channels.csv",
    ],
    Path("sql/anomaly_detection.sql"): [
        "weekly_spikes.csv",
        "spike_drivers.csv",
    ],
}


def split_queries(sql_text):
    """Split a .sql file into individual statements.

    Uses sqlite3.complete_statement so semicolons inside comments or strings
    don't break a query in half. Lines starting with "." (sqlite3 terminal
    commands like .headers on) are skipped.
    """
    queries, current = [], ""
    for line in sql_text.splitlines(keepends=True):
        if line.lstrip().startswith("."):
            continue
        current += line
        if sqlite3.complete_statement(current):
            queries.append(current.strip())
            current = ""
    return queries


def main():
    if not DB_FILE.exists():
        raise SystemExit(f"{DB_FILE} not found. Run DataCleanUp.py and load_to_sqlite.py first.")

    OUT_DIR.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_FILE)

    for sql_file, out_names in EXPORTS.items():
        queries = split_queries(sql_file.read_text())
        if len(queries) != len(out_names):
            raise SystemExit(
                f"{sql_file} has {len(queries)} queries but {len(out_names)} output names. "
                "Update EXPORTS in export_results.py to match."
            )

        for query, out_name in zip(queries, out_names):
            result = pd.read_sql_query(query, conn)
            result.to_csv(OUT_DIR / out_name, index=False)
            print(f"{out_name:<25} {len(result):>5} rows  (from {sql_file.name})")

    conn.close()
    print(f"\nSaved to {OUT_DIR}/")


if __name__ == "__main__":
    main()
