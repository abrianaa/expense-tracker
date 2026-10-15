import tkinter as tk
from tkinter import ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from database import ExpenseDatabase
from seed_data import seed
from analysis import generate_category_pie_chart, generate_daily_bar_chart

# 1. Initialize DB and seed dummy data if empty
db = ExpenseDatabase()
if db.count_expenses() == 0:
    seed(db, count=100)

# 2. Setup Tkinter window
root = tk.Tk()
root.title("Member C - Chart Integration Test")
root.geometry("1100x600")

# 3. Create frames for side-by-side charts
left_frame = ttk.Frame(root)
left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

right_frame = ttk.Frame(root)
right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

# 4. Embed Pie Chart
pie_fig = generate_category_pie_chart(db)
canvas_pie = FigureCanvasTkAgg(pie_fig, master=left_frame)
canvas_pie.draw()
canvas_pie.get_tk_widget().pack(fill=tk.BOTH, expand=True)

# 5. Embed Bar Chart
bar_fig = generate_daily_bar_chart(db)
canvas_bar = FigureCanvasTkAgg(bar_fig, master=right_frame)
canvas_bar.draw()
canvas_bar.get_tk_widget().pack(fill=tk.BOTH, expand=True)

root.mainloop()
db.close()