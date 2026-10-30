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

# Keep a copy of the extra duplicate rows for our records
removed_duplicates = cleaned_orders.loc[duplicate_rows].copy()

# Keep one copy of each exact duplicate row
cleaned_orders = cleaned_orders.drop_duplicates()

print("\nOrders left after removing duplicate rows:")
print(len(cleaned_orders))

# Find all rows that still share an order ID
repeated_ids = cleaned_orders["OrderID"].duplicated(keep=False)

print("\nRows with repeated order IDs:")
print(repeated_ids.sum())

# Keep the rows with repeated IDs for review
repeated_orders = cleaned_orders.loc[repeated_ids].copy()

# Keep only the rows without repeated IDs
cleaned_orders = cleaned_orders.loc[~repeated_ids].copy()

print("\nOrders left after removing repeated IDs:")
print(len(cleaned_orders))