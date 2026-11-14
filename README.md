# Credit Card Complaint Operations Analysis

**How well do credit card companies handle customer complaints, and when do complaint volumes spike?**

This project analyzes **89,601 credit card complaints** filed with the Consumer Financial Protection Bureau (CFPB) between December 2011 and April 2017. I cleaned the data in Python (pandas), stored it in SQLite, and used SQL to measure complaint trends, top issues, and on-time response rates by company. I then flagged weeks with unusually high complaint volume and traced each spike back to the issue that drove it. Results are summarized in Excel PivotTables and an interactive Tableau Public dashboard.

**[View the interactive Tableau dashboard](https://public.tableau.com/views/CreditCardComplaintOperationsAnalysis/Dashboard1)** · **[Read the findings deck (PDF)](slides/Credit%20Card%20Complaint%20Operations.pdf)**

![Tableau dashboard](images/dashboard.png)

## Key findings

1. **One major issuer lags far behind on response time.** Wells Fargo responded on time to **91.95%** of complaints, which means 327 late responses out of 4,060. The other nine highest-volume issuers all scored between **97.6% and 100%**. The industry-wide on-time rate is 98.9%.

2. **23 unusual complaint spikes in about 5.5 years.** The most extreme, relative to its baseline, came in May 2012 (513 complaints against a typical 273). The week of **September 5, 2016**, complaints about *"Unsolicited issuance of credit card"* jumped to 36 against a typical 10. That is the same week the Wells Fargo unauthorized-accounts scandal became public. The increase showed up at Citi, Synchrony, and Chase as well, which suggests the news prompted customers at many banks to check their accounts.

3. **Most spikes are broad, not single-issue.** In a typical spike, the top driving issue explained only **20–30%** of the extra complaints, so most spikes came from many issues rising at once. The exception is **February 2015**, when three spikes in a row were all driven by *"Closing/Cancelling account"* complaints. That was a sustained problem rather than a one-week blip.

## Recommendations

- **Investigate the response workflow at the lowest on-time performer.** A gap of 6+ percentage points against peers points to a process or staffing issue, not random variation.
- **Use the rolling 2-standard-deviation rule as an early-warning alert.** Flag the spike week and route the top driver issue to the team that owns it.
- **Monitor industry news as a complaint driver.** The September 2016 spike shows that one company's public scandal can raise complaint volume across all issuers.
- **Prioritize billing disputes.** At 16.9% of all complaints, billing disputes are the largest single issue.

## Method

| Step | What I did | Tool |
|---|---|---|
| Clean | Filtered 777,959 CFPB complaints to credit card products (covering CFPB's April 2017 product rename), removed prepaid cards and the partial final month, standardized columns and types | Python (pandas) |
| Store and query | Loaded into SQLite; wrote queries for monthly volume, top issues, on-time rate by company, response types, and channels | SQL (SQLite) |
| Anomaly detection | Counted complaints per week and flagged weeks more than **2 standard deviations above the previous 8 weeks' average** (the current week is excluded from its own baseline). For each spike, found the issue that rose most above its own 8-week average | SQL window functions |
| Summarize | PivotTables: on-time rate by company, top issues by year, response mix by company | Excel |
| Visualize | Dashboard: weekly trend with spikes highlighted, top issues, response types, on-time rate by company | Tableau Public |

Full row counts for each cleaning step are in [outputs/cleaning_log.txt](outputs/cleaning_log.txt).

**Notes and limitations**
- Complaint counts are **not adjusted for company size**. Larger issuers naturally receive more complaints, so this analysis compares *rates* (on-time %) across companies, not raw volume.
- "On time" is the CFPB's `Timely response?` flag (the company responded within 15 days). It measures speed, not whether the outcome was fair.
- Older CFPB response labels ("Closed with relief", "Closed without relief") were later replaced with monetary/non-monetary categories, so they appear as separate categories.
- Data covers December 2011 to April 2017, the period in this dataset.

## Project structure

```
├── DataCleanUp.py            # Step 1: filter and clean raw CFPB data
├── load_to_sqlite.py         # Step 2: load cleaned data into SQLite
├── sql/
│   ├── analysis.sql          # trend, top issues, on-time rate, responses, channels
│   └── anomaly_detection.sql # weekly spike detection + spike drivers
├── export_results.py         # Step 3: run the SQL and save results to outputs/
├── outputs/                  # query results (CSV) + cleaning log
├── excel/                    # PivotTable workbook
├── slides/                   # findings deck (PDF)
└── images/                   # dashboard screenshot
```

## How to run

1. **Set up Python**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. **Get the data.** Download [Consumer Complaints](https://www.kaggle.com/datasets/heemalichaudhari/consumer-complaints) from Kaggle and save `Consumer_Complaints.csv` to `data/raw/`. The raw file (~330 MB) is not in this repo.
3. **Run the pipeline**
   ```bash
   python DataCleanUp.py       # -> data/processed/credit_card_complaints.csv
   python load_to_sqlite.py    # -> data/complaints.db
   python export_results.py    # -> outputs/*.csv
   ```
4. **Explore the SQL directly** (optional)
   ```bash
   sqlite3 -header -column data/complaints.db < sql/analysis.sql
   ```

## Tools

Python (pandas) · SQL (SQLite) · Excel PivotTables · Tableau Public

## Data source

[CFPB Consumer Complaint Database](https://www.consumerfinance.gov/data-research/consumer-complaints/), via Kaggle. Public data, published by the U.S. Consumer Financial Protection Bureau.
