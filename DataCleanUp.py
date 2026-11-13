"""
Step 1: Clean the CFPB consumer complaints data down to credit card complaints.

Input:  data/raw/Consumer_Complaints.csv   (download from Kaggle: heemalichaudhari/consumer-complaints)
Output: data/processed/credit_card_complaints.csv
        outputs/cleaning_log.txt            (row counts at every step)

Run:    python DataCleanUp.py
"""

from pathlib import Path

import pandas as pd

RAW_FILE = Path("data/raw/Consumer_Complaints.csv")
OUT_FILE = Path("data/processed/credit_card_complaints.csv")
LOG_FILE = Path("outputs/cleaning_log.txt")

# CFPB renamed the product category in April 2017, so we need both labels.
CREDIT_CARD_PRODUCTS = ["Credit card", "Credit card or prepaid card"]

# The newer label also includes prepaid cards. These are the sub-products we keep.
CREDIT_CARD_SUBPRODUCTS = ["General-purpose credit card or charge card", "Store credit card"]

# Raw column name -> clean column name (only the columns we need)
COLUMNS = {
    "Complaint ID": "complaint_id",
    "Date received": "date_received",
    "Date sent to company": "date_sent_to_company",
    "Product": "product",
    "Sub-product": "sub_product",
    "Issue": "issue",
    "Company": "company",
    "State": "state",
    "Submitted via": "channel",
    "Company response to consumer": "company_response",
    "Timely response?": "timely_response",
}

log_lines = []


def log(step, df):
    """Record how many rows are left after each step."""
    line = f"{step:<55} {len(df):>9,} rows"
    print(line)
    log_lines.append(line)


# 1. Load
df = pd.read_csv(RAW_FILE, low_memory=False)
log("Loaded raw file (all products)", df)

# 2. Keep credit card complaints only
df = df[df["Product"].isin(CREDIT_CARD_PRODUCTS)]
log("Kept credit card products", df)

# Old label has no sub-product; new label must be a credit card sub-product (not prepaid)
is_old_label = df["Product"] == "Credit card"
is_credit_subproduct = df["Sub-product"].isin(CREDIT_CARD_SUBPRODUCTS)
df = df[is_old_label | is_credit_subproduct]
log("Removed prepaid / gift / payroll cards", df)

# 3. Keep useful columns and give them simple names
df = df[list(COLUMNS)].rename(columns=COLUMNS)

# 4. Fix data types
df["date_received"] = pd.to_datetime(df["date_received"], format="%m/%d/%Y")
df["date_sent_to_company"] = pd.to_datetime(df["date_sent_to_company"], format="%m/%d/%Y")
df["timely_response"] = df["timely_response"].map({"Yes": True, "No": False})

# Trim stray whitespace in text columns
text_cols = ["product", "sub_product", "issue", "company", "state", "channel", "company_response"]
for col in text_cols:
    df[col] = df[col].str.strip()

# 5. Duplicates (same complaint ID counted twice)
df = df.drop_duplicates(subset="complaint_id")
log("Removed duplicate complaint IDs", df)

# 6. Missing values
# Required fields: drop rows missing any of these (in practice there are none).
required = ["complaint_id", "date_received", "issue", "company", "company_response", "timely_response"]
df = df.dropna(subset=required)
log("Dropped rows missing required fields", df)

# State is blank for ~1% of rows. Dropping them would undercount complaints,
# so we label them "Unknown" instead.
missing_state = df["state"].isna().sum()
df["state"] = df["state"].fillna("Unknown")

# 7. Drop the last, partial month so monthly trends don't show a fake drop
last_date = df["date_received"].max()
last_full_month_end = last_date.to_period("M").start_time - pd.Timedelta(days=1)
if last_date < last_date.to_period("M").end_time.normalize():
    df = df[df["date_received"] <= last_full_month_end]
log(f"Dropped partial month after {last_full_month_end.date()}", df)

# 8. Helper columns for analysis
df["month"] = df["date_received"].dt.to_period("M").astype(str)  # e.g. "2016-03"
df["week_start"] = df["date_received"].dt.to_period("W-SUN").dt.start_time  # Monday of that week
df["days_to_company"] = (df["date_sent_to_company"] - df["date_received"]).dt.days

df = df.sort_values("date_received").reset_index(drop=True)

# 9. Save
OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUT_FILE, index=False)

summary = [
    "",
    f"Missing state filled with 'Unknown': {missing_state:,}",
    f"Date range: {df['date_received'].min().date()} to {df['date_received'].max().date()}",
    f"Companies: {df['company'].nunique():,}",
    f"Issues: {df['issue'].nunique():,}",
    f"On-time response rate: {df['timely_response'].mean():.1%}",
    f"Saved to: {OUT_FILE}",
]
for line in summary:
    print(line)
log_lines.extend(summary)

LOG_FILE.write_text("Cleaning log\n============\n" + "\n".join(log_lines) + "\n")
