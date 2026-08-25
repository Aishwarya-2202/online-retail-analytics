# Online Retail II — Sales & Customer Analytics

End-to-end analysis of ~1.07M UK e-commerce transactions (Dec 2009 – Dec 2011): data cleaning, revenue trend analysis, product & geographic performance, RFM customer segmentation, and cohort retention analysis.

**[📄 Full Report (PDF/DOCX)](./report/Online_Retail_Analytics_Report.docx)** · **[🐍 Analysis Script](./analysis.py)**

---

## Key Results

| Metric | Value |
|---|---|
| Revenue analyzed | £17.4M |
| Orders | 36,639 |
| Unique customers | 5,861 |
| Top 20% of customers' share of revenue | 77.3% |
| Repeat purchase rate | 72.3% |

- **Seasonality:** Revenue peaks every Sep–Nov (+132% vs. trough months) ahead of the holiday season.
- **Concentration:** UK accounts for 83.8% of revenue; top 20% of customers drive 77.3% of revenue (classic Pareto pattern).
- **Retention:** Steep drop-off in the first month after a customer's initial purchase is the biggest lever for revenue growth.

## Visualizations

| | |
|---|---|
| ![Monthly Revenue](charts/01_monthly_revenue_trend.png) | ![Top Products](charts/02_top_products.png) |
| ![Revenue by Country](charts/03_revenue_by_country.png) | ![RFM Segments](charts/04_rfm_segments.png) |

![Cohort Retention](charts/05_cohort_retention.png)

## Methodology

1. **Data Exploration** — inspected structure, types, missing values, duplicates, and distributions across both sheets of the source workbook.
2. **Data Cleaning** — removed exact duplicates, cancelled orders, non-product administrative codes (postage, discounts, bank charges), rows missing a Customer ID, and non-positive quantity/price rows.
3. **Analysis** — monthly revenue trend, top-product and country breakdowns, RFM (Recency-Frequency-Monetary) customer segmentation, and monthly cohort retention.
4. **Visualization** — 5 charts built with matplotlib.
5. **Reporting** — findings, limitations, and recommendations compiled into a structured report.

See [`report/Online_Retail_Analytics_Report.docx`](./report/Online_Retail_Analytics_Report.docx) for the full write-up, including limitations and business recommendations.

## Tech Stack

`Python` · `pandas` · `matplotlib` · `NumPy` · Excel (source data)

## Dataset

[UCI Machine Learning Repository — Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii) (not included in this repo due to size — see [Setup](#setup)).

## Setup

```bash
git clone https://github.com/<your-username>/online-retail-analytics.git
cd online-retail-analytics
pip install -r requirements.txt

# Download online_retail_II.xlsx from the UCI link above into data/
python analysis.py --input data/online_retail_II.xlsx --outdir charts
```

## Repo Structure

```
├── analysis.py              # Full cleaning + analysis + chart pipeline
├── requirements.txt
├── charts/                  # Generated visualizations
├── report/                  # Full written report (.docx)
└── README.md
```

## Limitations

- Rows with missing Customer ID (guest checkouts, ~23% of raw data) were excluded from customer-level analysis.
- Cancellations were removed rather than netted against original orders — figures are gross revenue.
- Final month of data (Dec 2011) is partial.
- No cost/margin data available — all figures are revenue-based, not profit-based.
