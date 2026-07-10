"""
analytics.py
------------
Turns raw expense records into insights using pandas, and produces
charts using matplotlib. This is where the "intermediate" data-analysis
skills come in.
"""

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

CHARTS_DIR = Path(__file__).parent / "charts"
CHARTS_DIR.mkdir(exist_ok=True)


def to_dataframe(expenses: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(expenses)
    if df.empty:
        return df
    df["date"] = pd.to_datetime(df["date"])
    df["month"] = df["date"].dt.to_period("M").astype(str)
    return df


def category_breakdown(df: pd.DataFrame) -> pd.Series:
    """Total spend per category, sorted descending."""
    if df.empty:
        return pd.Series(dtype=float)
    return df.groupby("category")["amount"].sum().sort_values(ascending=False)


def monthly_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Total spend per month, plus a running cumulative total."""
    if df.empty:
        return pd.DataFrame()
    monthly = df.groupby("month")["amount"].sum().sort_index()
    summary = monthly.to_frame(name="total")
    summary["cumulative"] = summary["total"].cumsum()
    return summary


def top_expenses(df: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame()
    return df.nlargest(n, "amount")[["date", "category", "amount", "description"]]


def check_budget_alerts(df: pd.DataFrame, budgets: dict, month: str = None) -> list[str]:
    """Compare current month's spend per category against set budgets."""
    if df.empty or not budgets:
        return []

    month = month or df["month"].max()
    month_df = df[df["month"] == month]
    spend_by_cat = month_df.groupby("category")["amount"].sum()

    alerts = []
    for category, limit in budgets.items():
        spent = spend_by_cat.get(category, 0)
        if spent > limit:
            alerts.append(
                f"⚠️  Over budget on '{category}': spent {spent:.2f} / limit {limit:.2f}"
            )
        elif spent > 0.8 * limit:
            alerts.append(
                f"⚡ Close to budget on '{category}': spent {spent:.2f} / limit {limit:.2f}"
            )
    return alerts


def plot_category_pie(df: pd.DataFrame, save_as: str = "category_breakdown.png"):
    breakdown = category_breakdown(df)
    if breakdown.empty:
        print("No data to plot.")
        return None

    plt.figure(figsize=(7, 7))
    plt.pie(breakdown, labels=breakdown.index, autopct="%1.1f%%", startangle=90)
    plt.title("Spending by Category")
    plt.tight_layout()

    out_path = CHARTS_DIR / save_as
    plt.savefig(out_path)
    plt.close()
    return out_path


def plot_monthly_trend(df: pd.DataFrame, save_as: str = "monthly_trend.png"):
    summary = monthly_summary(df)
    if summary.empty:
        print("No data to plot.")
        return None

    plt.figure(figsize=(9, 5))
    plt.plot(summary.index, summary["total"], marker="o", label="Monthly total")
    plt.plot(summary.index, summary["cumulative"], marker="s", linestyle="--", label="Cumulative")
    plt.xlabel("Month")
    plt.ylabel("Amount")
    plt.title("Monthly Spending Trend")
    plt.legend()
    plt.xticks(rotation=45)
    plt.tight_layout()

    out_path = CHARTS_DIR / save_as
    plt.savefig(out_path)
    plt.close()
    return out_path
