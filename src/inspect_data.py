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

# Check whether each order has a zone listed in zones.csv
zone_present = orders["ZoneID"].notna()
zone_known = orders["ZoneID"].isin(zones["ZoneID"])

# Find orders where the zone is present but not recognized
unknown_zones = zone_present & ~zone_known

print("\nOrders with unknown zones:")
print(unknown_zones.sum())

print("\nExamples of orders with unknown zones")
print(orders.loc[unknown_zones, ["OrderID", "ZoneID"]].head())