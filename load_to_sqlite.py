"""
Step 2: Load the cleaned CSV into a SQLite database so it can be queried with SQL.

Input:  data/processed/credit_card_complaints.csv  (from DataCleanUp.py)
Output: data/complaints.db  (table: complaints)
"""

import sqlite3

import pandas as pd

# sub_product is blank for most rows, so tell pandas it's text to avoid a mixed-type warning
df = pd.read_csv(
    "data/processed/credit_card_complaints.csv",
    dtype={"sub_product": "string"},
)

conn = sqlite3.connect("data/complaints.db")
df.to_sql("complaints", conn, if_exists="replace", index=False)
conn.close()
print(f"Loaded {len(df):,} rows into data/complaints.db")
