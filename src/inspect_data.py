from pathlib import Path
import pandas as pd

# Find the main project folder
project_folder = Path(__file__).resolve().parent.parent

# Read the two CSV files
orders = pd.read_csv(project_folder / "data" / "raw" / "orders.csv")
zones = pd.read_csv(project_folder / "data" / "raw" / "zones.csv")

# Display the number of records and a small preview
print("Number of orders:", len(orders))
print("\nFirst five orders:")
print(orders.head())

print("\nWarehouse zones:")
print(zones)

# Counting missing values in each column
print("\nMissing values by column:")
print(orders.isna().sum())

# Count repeated orderIDs after their first occurance
print("\nDuplicate order IDs:")
print(orders["OrderID"].duplicated().sum())

# Show all the status labels, including missing values
print("\nStatus labels:")
print(orders["Status"].value_counts(dropna=False))