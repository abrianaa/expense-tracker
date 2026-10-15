"""
analysis.py - Data Processing and Visualization Module (Member C)
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from database import ExpenseDatabase


def generate_category_pie_chart(db: ExpenseDatabase) -> plt.Figure:
    """Generate a pie chart showing total expenses per category."""
    totals = db.get_category_totals()
    fig, ax = plt.subplots(figsize=(5, 4))
    
    if not totals:
        ax.text(0.5, 0.5, "No Expense Data Available", ha="center", va="center", fontsize=11)
        ax.axis("off")
        return fig

    categories = [t["category"] for t in totals]
    amounts = [t["total"] for t in totals]

    colors = plt.cm.Set3(range(len(categories)))
    ax.pie(
        amounts,
        labels=categories,
        autopct="%1.1f%%",
        startangle=90,
        colors=colors,
        wedgeprops={"edgecolor": "white", "linewidth": 1.2},
    )
    ax.set_title("Expenses by Category", fontsize=12, pad=10)
    ax.axis("equal")
    fig.tight_layout()
    return fig


def generate_daily_bar_chart(db: ExpenseDatabase) -> plt.Figure:
    """Generate a bar chart showing spending trends over time."""
    df = db.get_expenses_df()
    fig, ax = plt.subplots(figsize=(6, 4))
    
    if df.empty:
        ax.text(0.5, 0.5, "No Expense Data Available", ha="center", va="center", fontsize=11)
        ax.axis("off")
        return fig

    daily_totals = (
        df.groupby("date")["amount"]
        .sum()
        .reset_index()
        .sort_values("date")
    )

    date_labels = daily_totals["date"].dt.strftime("%Y-%m-%d")
    bars = ax.bar(date_labels, daily_totals["amount"], color="#5b9bd5", width=0.5)
    
    ax.bar_label(bars, fmt="₹%.0f", padding=2, fontsize=8)
    ax.set_title("Daily Spending Trends", fontsize=12, pad=10)
    ax.set_xlabel("Date", fontsize=9)
    ax.set_ylabel("Total Spent", fontsize=9)
    
    ax.yaxis.set_major_formatter(ticker.StrMethodFormatter("₹{x:,.0f}"))
    ax.tick_params(axis="x", rotation=45, labelsize=8)
    fig.tight_layout()
    return fig


def generate_budget_chart(db: ExpenseDatabase) -> plt.Figure:
    """Generate a Budget vs Actual spending comparison bar chart."""
    statuses = db.get_budget_status()
    fig, ax = plt.subplots(figsize=(6, 4))

    if not statuses:
        ax.text(0.5, 0.5, "No Budget Limits Set", ha="center", va="center", fontsize=11)
        ax.axis("off")
        return fig

    categories = [s["category"] for s in statuses]
    limits = [s["limit"] for s in statuses]
    spent = [s["spent"] for s in statuses]

    x = range(len(categories))
    width = 0.35

    ax.bar([i - width/2 for i in x], limits, width, label="Budget Limit", color="#a5d6a7")
    ax.bar([i + width/2 for i in x], spent, width, label="Actual Spent", color="#ef9a9a")

    ax.set_title("Budget vs Actual Spending", fontsize=12, pad=10)
    ax.set_xticks(list(x))
    ax.set_xticklabels(categories, rotation=30, ha="right", fontsize=8)
    ax.set_ylabel("Amount (₹)", fontsize=9)
    ax.legend(fontsize=8)
    ax.yaxis.set_major_formatter(ticker.StrMethodFormatter("₹{x:,.0f}"))
    fig.tight_layout()
    return fig