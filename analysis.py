"""
Online Retail II — Sales & Customer Analytics
================================================
Cleans, analyzes, and visualizes ~1.07M UK e-commerce transaction records
(UCI "Online Retail II" dataset) to surface revenue trends, top products,
geographic performance, customer segmentation (RFM), and cohort retention.

Usage:
    python analysis.py --input data/online_retail_II.xlsx --outdir charts

Dataset source:
    https://archive.ics.uci.edu/dataset/502/online+retail+ii
"""

import argparse
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

BLUE, PURPLE, GREEN, RED = "#2563eb", "#7c3aed", "#059669", "#dc2626"


# ---------------------------------------------------------------------------
# 1. LOAD
# ---------------------------------------------------------------------------
def load_data(path: str) -> pd.DataFrame:
    df1 = pd.read_excel(path, sheet_name="Year 2009-2010")
    df2 = pd.read_excel(path, sheet_name="Year 2010-2011")
    df = pd.concat([df1, df2], ignore_index=True)
    return df


# ---------------------------------------------------------------------------
# 2. CLEAN
# ---------------------------------------------------------------------------
NON_PRODUCT_CODES = [
    "POST", "DOT", "M", "m", "C2", "D", "S",
    "BANK CHARGES", "AMAZONFEE", "PADS", "CRUK", "B",
]


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["Invoice"] = df["Invoice"].astype(str)
    df["StockCode"] = df["StockCode"].astype(str)

    df["IsCancelled"] = df["Invoice"].str.startswith("C")
    df["IsNonProduct"] = df["StockCode"].str.upper().isin(
        [c.upper() for c in NON_PRODUCT_CODES]
    )

    df = df.drop_duplicates()

    clean = df[
        (~df["IsCancelled"])
        & (~df["IsNonProduct"])
        & (df["Customer ID"].notna())
        & (df["Quantity"] > 0)
        & (df["Price"] > 0)
    ].copy()

    clean["CustomerID"] = clean["Customer ID"].astype(int)
    clean["Revenue"] = clean["Quantity"] * clean["Price"]
    clean["InvoiceDate"] = pd.to_datetime(clean["InvoiceDate"])
    clean["YearMonth"] = clean["InvoiceDate"].dt.to_period("M").astype(str)
    return clean


# ---------------------------------------------------------------------------
# 3. ANALYSIS
# ---------------------------------------------------------------------------
def rfm_segments(clean: pd.DataFrame) -> pd.DataFrame:
    snapshot = clean["InvoiceDate"].max() + pd.Timedelta(days=1)
    rfm = clean.groupby("CustomerID").agg(
        Recency=("InvoiceDate", lambda x: (snapshot - x.max()).days),
        Frequency=("Invoice", "nunique"),
        Monetary=("Revenue", "sum"),
    ).reset_index()

    rfm["R_score"] = pd.qcut(rfm["Recency"], 4, labels=[4, 3, 2, 1]).astype(int)
    rfm["F_score"] = pd.qcut(
        rfm["Frequency"].rank(method="first"), 4, labels=[1, 2, 3, 4]
    ).astype(int)
    rfm["M_score"] = pd.qcut(
        rfm["Monetary"].rank(method="first"), 4, labels=[1, 2, 3, 4]
    ).astype(int)
    rfm["RFM_Score"] = rfm["R_score"] + rfm["F_score"] + rfm["M_score"]

    def segment(row):
        if row["RFM_Score"] >= 10:
            return "Champions/Loyal"
        elif row["RFM_Score"] >= 7:
            return "Potential Loyalist"
        elif row["RFM_Score"] >= 5:
            return "At Risk"
        return "Lost/Low Value"

    rfm["Segment"] = rfm.apply(segment, axis=1)
    return rfm


def cohort_retention(clean: pd.DataFrame) -> pd.DataFrame:
    c = clean.copy()
    c["OrderMonth"] = c["InvoiceDate"].dt.to_period("M")
    first = c.groupby("CustomerID")["OrderMonth"].min().reset_index()
    first.columns = ["CustomerID", "CohortMonth"]
    c = c.merge(first, on="CustomerID")
    c["CohortIndex"] = (c["OrderMonth"] - c["CohortMonth"]).apply(lambda x: x.n)

    counts = c.groupby(["CohortMonth", "CohortIndex"])["CustomerID"].nunique().reset_index()
    pivot = counts.pivot(index="CohortMonth", columns="CohortIndex", values="CustomerID")
    return pivot.divide(pivot.iloc[:, 0], axis=0)


# ---------------------------------------------------------------------------
# 4. VISUALIZE
# ---------------------------------------------------------------------------
def plot_monthly_revenue(clean, outdir):
    monthly = clean.groupby("YearMonth")["Revenue"].sum().reset_index()
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(monthly["YearMonth"], monthly["Revenue"], marker="o", color=BLUE, linewidth=2)
    ax.set_title("Monthly Revenue Trend", fontsize=13, fontweight="bold")
    ax.set_ylabel("Revenue (£)")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, p: f"£{x/1e6:.1f}M"))
    plt.xticks(rotation=60, fontsize=8)
    ax.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(outdir, "01_monthly_revenue_trend.png"), dpi=150)
    plt.close()


def plot_top_products(clean, outdir, n=10):
    top = clean.groupby("Description")["Revenue"].sum().sort_values(ascending=False).head(n)
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.barh(top.index[::-1], top.values[::-1], color=BLUE)
    ax.set_title(f"Top {n} Products by Revenue", fontsize=13, fontweight="bold")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, p: f"£{x/1e3:.0f}K"))
    plt.tight_layout()
    plt.savefig(os.path.join(outdir, "02_top_products.png"), dpi=150)
    plt.close()


def plot_revenue_by_country(clean, outdir, n=10):
    country = clean.groupby("Country")["Revenue"].sum().sort_values(ascending=False).head(n)
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.bar(country.index, country.values, color=[BLUE] + [PURPLE] * (n - 1))
    ax.set_title("Revenue by Country (Top 10)", fontsize=13, fontweight="bold")
    ax.yaxis.set_major_formatter(
        mticker.FuncFormatter(lambda x, p: f"£{x/1e6:.1f}M" if x >= 1e6 else f"£{x/1e3:.0f}K")
    )
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(os.path.join(outdir, "03_revenue_by_country.png"), dpi=150)
    plt.close()


def plot_rfm_segments(rfm, outdir):
    seg = rfm.groupby("Segment").agg(Customers=("CustomerID", "count"), Revenue=("Monetary", "sum"))
    seg["PctCustomers"] = seg["Customers"] / seg["Customers"].sum() * 100
    seg["PctRevenue"] = seg["Revenue"] / seg["Revenue"].sum() * 100
    order = ["Champions/Loyal", "Potential Loyalist", "At Risk", "Lost/Low Value"]
    seg = seg.loc[order]

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    axes[0].bar(seg.index, seg["PctCustomers"], color=GREEN)
    axes[0].set_title("% of Customers by Segment")
    axes[0].tick_params(axis="x", rotation=20)
    axes[1].bar(seg.index, seg["PctRevenue"], color=RED)
    axes[1].set_title("% of Revenue by Segment")
    axes[1].tick_params(axis="x", rotation=20)
    plt.tight_layout()
    plt.savefig(os.path.join(outdir, "04_rfm_segments.png"), dpi=150)
    plt.close()


def plot_cohort_retention(retention, outdir):
    sub = retention.iloc[:18, :12]
    fig, ax = plt.subplots(figsize=(11, 7))
    im = ax.imshow(sub.values, cmap="Blues", aspect="auto", vmin=0, vmax=0.6)
    ax.set_xticks(range(sub.shape[1]))
    ax.set_xticklabels(sub.columns)
    ax.set_yticks(range(sub.shape[0]))
    ax.set_yticklabels([str(i) for i in sub.index])
    ax.set_title("Customer Retention by Monthly Cohort", fontsize=13, fontweight="bold")
    plt.colorbar(im, label="Retention Rate")
    plt.tight_layout()
    plt.savefig(os.path.join(outdir, "05_cohort_retention.png"), dpi=150)
    plt.close()


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/online_retail_II.xlsx")
    parser.add_argument("--outdir", default="charts")
    args = parser.parse_args()

    os.makedirs(args.outdir, exist_ok=True)

    print("Loading data...")
    raw = load_data(args.input)
    print(f"Raw rows: {len(raw):,}")

    print("Cleaning data...")
    clean = clean_data(raw)
    print(f"Clean rows: {len(clean):,} ({len(clean)/len(raw):.1%} of raw)")
    print(f"Total revenue: £{clean['Revenue'].sum():,.2f}")

    print("Running RFM segmentation...")
    rfm = rfm_segments(clean)

    print("Running cohort retention analysis...")
    retention = cohort_retention(clean)

    print("Generating charts...")
    plot_monthly_revenue(clean, args.outdir)
    plot_top_products(clean, args.outdir)
    plot_revenue_by_country(clean, args.outdir)
    plot_rfm_segments(rfm, args.outdir)
    plot_cohort_retention(retention, args.outdir)

    print(f"Done. Charts saved to '{args.outdir}/'")


if __name__ == "__main__":
    main()
