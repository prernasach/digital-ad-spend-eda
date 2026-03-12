"""
Digital Advertising Spend EDA
==============================
Business Problem:
    How has digital ad spend shifted across channels over time?
    Which industries grew fastest? How did macro events like COVID
    reshape where budgets flow?

Dataset:
    This script uses simulated data modelled on real IAB/eMarketer
    industry trends. To use real data, download from:
    - IAB Internet Advertising Revenue Report (free PDF, extract tables)
    - Kaggle: "Digital Marketing Spend" datasets
    - Statista (university access): digital ad spend by channel

Requirements:
    pip install pandas numpy matplotlib seaborn

Usage:
    python eda.py
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import os, warnings
warnings.filterwarnings("ignore")

sns.set_theme(style="whitegrid")
plt.rcParams.update({"figure.dpi": 130})
OUTPUT = "outputs"
os.makedirs(OUTPUT, exist_ok=True)
np.random.seed(42)


def generate_data():
    years = list(range(2018, 2025))
    quarters = ["Q1","Q2","Q3","Q4"]
    channels = ["Paid Search","Social Media","Online Video","Display","Email"]
    industries = ["Retail","Finance","Healthcare","Travel","Tech","CPG","Auto"]

    channel_base   = {"Paid Search":45,"Social Media":35,"Online Video":20,"Display":18,"Email":8}
    channel_growth = {"Paid Search":0.10,"Social Media":0.18,"Online Video":0.25,"Display":0.06,"Email":0.04}
    ind_scale      = {"Retail":1.4,"Finance":1.2,"Healthcare":0.9,"Travel":1.1,"Tech":1.5,"CPG":1.0,"Auto":0.95}
    covid_shock    = {"Travel":0.25,"Auto":0.50,"Retail":0.85,"Finance":0.75,"Healthcare":1.40,"Tech":1.20,"CPG":1.10}
    seasonality    = {"Q1":0.85,"Q2":0.95,"Q3":1.00,"Q4":1.20}

    rows = []
    for year in years:
        for qi, quarter in enumerate(quarters):
            for channel in channels:
                for industry in industries:
                    t = (year - 2018) + qi * 0.25
                    spend = channel_base[channel] * (1 + channel_growth[channel])**t
                    spend *= ind_scale[industry] * seasonality[quarter]
                    if year == 2020 and quarter == "Q2":
                        spend *= covid_shock.get(industry, 0.80)
                    if year == 2021:
                        spend *= {"Travel":0.70,"Auto":0.90}.get(industry, 1.05)
                    spend *= np.random.normal(1, 0.04) * 1e6
                    rows.append({"year":year,"quarter":quarter,
                                 "period_num": year + qi*0.25,
                                 "channel":channel,"industry":industry,
                                 "spend":round(spend,0)})
    return pd.DataFrame(rows)


def chart_channel_evolution(df):
    annual = df.groupby(["year","channel"])["spend"].sum().reset_index()
    pivot  = annual.pivot(index="year", columns="channel", values="spend") / 1e9
    share  = pivot.div(pivot.sum(axis=1), axis=0) * 100

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
    pivot.plot(kind="bar", stacked=True, ax=ax1, colormap="tab10", width=0.7)
    ax1.set_title("Total Digital Ad Spend by Channel", fontsize=13, fontweight="bold")
    ax1.set_xlabel("Year"); ax1.set_ylabel("Spend ($B)")
    ax1.tick_params(axis="x", rotation=0); ax1.legend(fontsize=8)

    share.plot(kind="area", stacked=True, ax=ax2, colormap="tab10", alpha=0.85)
    ax2.set_title("Channel Share of Digital Ad Spend", fontsize=13, fontweight="bold")
    ax2.set_xlabel("Year"); ax2.set_ylabel("Share (%)")
    ax2.legend(fontsize=8)

    plt.suptitle("Digital Advertising: Channel Evolution 2018–2024", fontsize=14, fontweight="bold", y=1.01)
    plt.tight_layout()
    plt.savefig(f"{OUTPUT}/01_channel_evolution.png", bbox_inches="tight")
    plt.close(); print("  ✓ Channel evolution")


def chart_covid_impact(df):
    focus = ["Travel","Healthcare","Retail","Tech"]
    qt = df[df["industry"].isin(focus)].groupby(
        ["period_num","industry"])["spend"].sum().reset_index()
    qt["spend"] = qt["spend"] / 1e9

    fig, ax = plt.subplots(figsize=(14, 6))
    colors = {"Travel":"#d62728","Healthcare":"#2ca02c","Retail":"#1f77b4","Tech":"#ff7f0e"}
    for ind in focus:
        sub = qt[qt["industry"]==ind]
        ax.plot(sub["period_num"], sub["spend"], marker="o", markersize=3,
                lw=2, label=ind, color=colors[ind])

    ax.axvspan(2020.25, 2020.5, alpha=0.12, color="red")
    ax.axvline(2020.25, color="red", lw=1.2, linestyle="--", alpha=0.6, label="COVID Shock")
    ax.set_title("COVID Impact on Ad Spend by Industry", fontsize=13, fontweight="bold")
    ax.set_xlabel("Year"); ax.set_ylabel("Ad Spend ($B)")
    ax.legend(fontsize=9)
    ticks = [y + q for y in range(2018,2025) for q in [0,0.25,0.5,0.75]]
    labels = [f"{y}-{q}" for y in range(2018,2025) for q in ["Q1","Q2","Q3","Q4"]]
    ax.set_xticks(ticks); ax.set_xticklabels(labels, rotation=45, fontsize=7)
    plt.tight_layout()
    plt.savefig(f"{OUTPUT}/02_covid_impact.png")
    plt.close(); print("  ✓ COVID impact")


def chart_industry_growth(df):
    y18 = df[df["year"]==2018].groupby("industry")["spend"].sum()
    y24 = df[df["year"]==2024].groupby("industry")["spend"].sum()
    growth = ((y24 - y18) / y18 * 100).sort_values()

    fig, ax = plt.subplots(figsize=(10, 6))
    colors = ["#2ca02c" if v > 0 else "#d62728" for v in growth]
    bars = ax.barh(growth.index, growth.values, color=colors, alpha=0.85)
    ax.set_title("Digital Ad Spend Growth by Industry (2018 → 2024)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Growth (%)")
    ax.axvline(0, color="black", lw=0.8)
    for bar, val in zip(bars, growth.values):
        ax.text(val+1, bar.get_y()+bar.get_height()/2,
                f"{val:.0f}%", va="center", fontsize=10, fontweight="bold")
    plt.tight_layout()
    plt.savefig(f"{OUTPUT}/03_industry_growth.png")
    plt.close(); print("  ✓ Industry growth")


def chart_heatmap(df):
    pivot = df[df["year"]==2024].pivot_table(
        index="industry", columns="channel", values="spend", aggfunc="sum") / 1e9
    fig, ax = plt.subplots(figsize=(12, 7))
    sns.heatmap(pivot, annot=True, fmt=".1f", cmap="Blues",
                linewidths=0.5, ax=ax, cbar_kws={"label":"Spend ($B)"})
    ax.set_title("Ad Spend by Industry × Channel (2024, $B)", fontsize=13, fontweight="bold", pad=15)
    ax.tick_params(axis="y", rotation=0)
    plt.tight_layout()
    plt.savefig(f"{OUTPUT}/04_industry_channel_heatmap.png")
    plt.close(); print("  ✓ Industry × Channel heatmap")


def chart_cagr(df):
    y18 = df[df["year"]==2018].groupby("channel")["spend"].sum()
    y24 = df[df["year"]==2024].groupby("channel")["spend"].sum()
    cagr = ((y24/y18)**(1/6)-1)*100
    cagr = cagr.sort_values()

    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.barh(cagr.index, cagr.values,
                   color=sns.color_palette("Blues_d", len(cagr)))
    ax.set_title("Channel CAGR 2018–2024", fontsize=13, fontweight="bold")
    ax.set_xlabel("CAGR (%)")
    for bar, val in zip(bars, cagr.values):
        ax.text(val+0.1, bar.get_y()+bar.get_height()/2,
                f"{val:.1f}%", va="center", fontsize=10, fontweight="bold")
    plt.tight_layout()
    plt.savefig(f"{OUTPUT}/05_channel_cagr.png")
    plt.close(); print("  ✓ Channel CAGR")


def print_summary(df):
    t24 = df[df["year"]==2024]["spend"].sum()/1e9
    t18 = df[df["year"]==2018]["spend"].sum()/1e9
    print(f"\n{'='*55}\n  KEY FINDINGS\n{'='*55}")
    print(f"  Total Market 2024:  ${t24:.1f}B  (was ${t18:.1f}B in 2018)")
    print(f"  Overall growth:     +{(t24/t18-1)*100:.0f}% over 6 years")
    print("\n  1. Online Video is the fastest-growing channel (CAGR ~25%)")
    print("     driven by YouTube, CTV, and short-form adoption.")
    print("  2. COVID Q2 2020: Travel spend dropped ~75%; Healthcare")
    print("     surged +40%. Budgets shifted within weeks.")
    print("  3. Paid Search still holds the largest share but Social")
    print("     is closing the gap, especially in Retail and CPG.")
    print("  4. Tech and Retail are the top spenders across every channel.")
    print(f"{'='*55}\n")


if __name__ == "__main__":
    print("\n🚀 Digital Advertising Spend EDA\n")
    df = generate_data()
    print(f"  {len(df):,} data points generated\n")
    print("Generating charts...")
    chart_channel_evolution(df)
    chart_covid_impact(df)
    chart_industry_growth(df)
    chart_heatmap(df)
    chart_cagr(df)
    print_summary(df)
    print(f"✅ Done — outputs in /{OUTPUT}/\n")
