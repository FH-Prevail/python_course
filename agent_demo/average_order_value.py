# average_order_value.py
# Written by an AI for the question: "What is the average order value per country?"
import pandas as pd

data = pd.read_csv("orders_2025.csv").drop_duplicates()      # remove repeated rows
data["Revenue"] = data["Quantity"] * data["UnitPrice"]      # the value of each order line

average_order_value = data.groupby("Country")["Revenue"].mean().sort_values(ascending=False)
print(average_order_value.round(2))
