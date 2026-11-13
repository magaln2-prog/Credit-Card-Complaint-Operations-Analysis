import sqlite3
import pandas as pd

df = pd.read_csv("data/processed/credit_card_complaints.csv")
conn = sqlite3.connect("data/complaints.db")
df.to_sql("complaints", conn, if_exists="replace", index=False)
conn.close()
print(f"Loaded {len(df):,} rows into data/complaints.db")
