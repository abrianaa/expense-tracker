import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker  # Added for currency formatting

def get_mock_dataframe() -> pd.DataFrame:
    """Return a mock expense DataFrame with realistic dummy records."""
    records = [
        {"date": "2026-07-01", "category": "Groceries", "amount": 58.40, "description": "Weekly grocery run"},
        {"date": "2026-07-01", "category": "Transport", "amount": 15.00, "description": "Gas fill-up"},
        {"date": "2026-07-02", "category": "Dining", "amount": 24.75, "description": "Lunch with coworker"},
        {"date": "2026-07-02", "category": "Entertainment", "amount": 12.50, "description": "Movie rental"},
        {"date": "2026-07-03", "category": "Utilities", "amount": 98.20, "description": "Electric bill"},
        {"date": "2026-07-03", "category": "Groceries", "amount": 32.10, "description": "Produce and snacks"},
        {"date": "2026-07-04", "category": "Health", "amount": 22.00, "description": "Pharmacy purchase"},
        {"date": "2026-07-04", "category": "Transport", "amount": 8.60, "description": "Bus pass"},
        {"date": "2026-07-05", "category": "Groceries", "amount": 45.30, "description": "Grocery top-up"},
        {"date": "2026-07-05", "category": "Dining", "amount": 18.40, "description": "Dinner takeaway"},
        {"date": "2026-07-06", "category": "Savings", "amount": 100.00, "description": "Emergency fund transfer"},
        {"date": "2026-07-06", "category": "Entertainment", "amount": 29.99, "description": "Streaming subscription"},
        {"date": "2026-07-07", "category": "Transport", "amount": 19.70, "description": "Ride share"},
        {"date": "2026-07-07", "category": "Groceries", "amount": 60.15, "description": "Weekend groceries"},
        {"date": "2026-07-08", "category": "Dining", "amount": 33.20, "description": "Brunch"},
        {"date": "2026-07-08", "category": "Utilities", "amount": 45.60, "description": "Water bill"},
        {"date": "2026-07-09", "category": "Health", "amount": 14.00, "description": "Vitamins"},
        {"date": "2026-07-09", "category": "Entertainment", "amount": 47.50, "description": "Concert ticket"},
        {"date": "2026-07-10", "category": "Transport", "amount": 12.00, "description": "Train fare"},
        {"date": "2026-07-10", "category": "Groceries", "amount": 52.85, "description": "Market shopping"},
    ]
    df = pd.DataFrame(records)
    df["date"] = pd.to_datetime(df["date"]).dt.date
    return df


def generate_category_pie_chart(df: pd.DataFrame) -> plt.Figure:
    """Generate a pie chart for expense categories."""
    if df.empty:
        fig, ax = plt.subplots(figsize=(7, 7))
        ax.text(0.5, 0.5, "No Data", ha="center", va="center")
        ax.set_axis_off()
        return fig

    category_totals = df.groupby("category")["amount"].sum().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(7, 7))
    
    # Grab a nice pastel color palette
    colors = plt.cm.Set3(range(len(category_totals)))

    ax.pie(
        category_totals,
        labels=category_totals.index,
        autopct="%1.1f%%",
        startangle=90,
        colors=colors,
        wedgeprops={"edgecolor": "white", "linewidth": 1.5},
    )
    ax.set_title("Expenses by Category")
    ax.axis("equal")
    return fig


def generate_daily_bar_chart(df: pd.DataFrame) -> plt.Figure:
    """Generate a bar chart showing daily expense totals."""
    if df.empty:
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.text(0.5, 0.5, "No Data", ha="center", va="center")
        ax.set_axis_off()
        return fig

    daily_totals = (
        df.groupby("date")["amount"]
        .sum()
        .reset_index()
        .sort_values("date")
    )
    fig, ax = plt.subplots(figsize=(10, 5))
    
    # Save the bar container to a variable
    bars = ax.bar(daily_totals["date"].astype(str), daily_totals["amount"], color="#5b9bd5")
    
    # Automatically add the exact amounts on top of each bar
    ax.bar_label(bars, fmt='₹%.2f', padding=3)
    
    ax.set_title("Daily Spending Trends")
    ax.set_xlabel("Date")
    ax.set_ylabel("Total Spent")
    
    # Format the Y-axis ticks to show the currency symbol
    ax.yaxis.set_major_formatter(ticker.StrMethodFormatter('₹{x:,.0f}'))
    
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    return fig


# --- TEST BLOCK ---
# This code only runs if you execute this file directly. 
# Member A's code will ignore this part when they import your functions.

if __name__ == "__main__":
    # 1. Grab the dummy data
    df = get_mock_dataframe()
    
    # 2. Generate both charts
    pie_fig = generate_category_pie_chart(df)
    bar_fig = generate_daily_bar_chart(df)
    
    # 3. Force Matplotlib to pop them open so you can see them!
    plt.show()