import pandas as pd
import matplotlib.pyplot as plt

# 1. Dummy expense data (simulates database output)
data = {
    'Category': ['Food', 'Transport', 'Utilities', 'Entertainment', 'Food', 'Transport'],
    'Amount': [250, 120, 500, 300, 150, 80]
}

# 2. Load into Pandas DataFrame
df = pd.DataFrame(data)

# 3. Aggregate total spent per category
category_totals = df.groupby('Category')['Amount'].sum()

print("--- Aggregated Expenses ---")
print(category_totals)

# 4. Generate a Pie Chart
plt.figure(figsize=(6, 6))
category_totals.plot(kind='pie', autopct='%1.1f%%', startangle=90)
plt.title('Expense Breakdown by Category')
plt.ylabel('') # Remove default y-axis label

# Display the window
plt.show()