from pathlib import Path
import pandas as pd

# Find the main project folder
project_folder = Path(__file__).resolve().parent.parent

# Read the orders file
orders = pd.read_csv(project_folder / "data" / "raw" / "orders.csv")

# Make a copy to clean
cleaned_orders = orders.copy()

# Remove extra spaces from the status
cleaned_orders["Status"] = cleaned_orders["Status"].str.strip()

# Fix the status capitalization
cleaned_orders["Status"] = cleaned_orders["Status"].str.capitalize()

# Show the status counts after cleaning
print("\nStatus counts after cleaning:")
print(cleaned_orders["Status"].value_counts(dropna=False))

# Count rows where every column matches another row
duplicate_rows = cleaned_orders.duplicated()

print("\nExtra duplicate rows:")
print(duplicate_rows.sum())