from pathlib import Path
import pandas as pd

# Find the main project folder
project_folder = Path(__file__).resolve().parent.parent

# Read the orders and zones file
orders = pd.read_csv(project_folder / "data" / "raw" / "orders.csv")
zones = pd.read_csv(project_folder / "data" / "raw" / "zones.csv")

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

# Find orders with a missing value in any column
missing_values = cleaned_orders.isna().any(axis=1)

print("\nOrders with missing values:")
print(missing_values.sum())

# Keep orders with missing values for review
missing_orders = cleaned_orders.loc[missing_values].copy()

# Keep orders that have all required values
cleaned_orders = cleaned_orders.loc[~missing_values].copy()

print("\nOrders left after removing missing values:")
print(len(cleaned_orders))

# Find orders with a zone that is not in the zone list
zone_known = cleaned_orders["ZoneID"].isin(zones["ZoneID"])
unknown_zones = ~zone_known

print("\nOrders with unknown zones:")
print(unknown_zones.sum())

# Keep orders with unknown zones for review
unknown_zone_orders = cleaned_orders.loc[unknown_zones].copy()

# Keep orders with a known zone
cleaned_orders = cleaned_orders.loc[~unknown_zones].copy()

print("\nOrders left after removing unknown zones:")
print(len(cleaned_orders))

# List the statuses an order can have
allowed_statuses = ["Completed", "Rejected", "Error"]

# Find orders with a status outside the list
status_known = cleaned_orders["Status"].isin(allowed_statuses)
unknown_statuses = ~status_known

print("\nOrders with an unknown status:")
print(unknown_statuses.sum())

# Keep orders with unknown statuses for review
unknown_status_orders = cleaned_orders.loc[unknown_statuses].copy()

# Keep orders with an allowed status
cleaned_orders = cleaned_orders.loc[~unknown_statuses].copy()

# Try reading the item counts as numbers
item_counts = pd.to_numeric(
    cleaned_orders["ItemCount"],
    errors="coerce"
)

# Find item counts that could not be read as numbers
invalid_item_counts = item_counts.isna()

print("\nItem counts that are not numbers:")
print(invalid_item_counts.sum())

# Find item counts that are zero or negative
items_not_positive = item_counts <= 0

# Find item counts that are not whole numbers
items_not_whole = item_counts % 1 != 0

print("\nItem counts that are zero or negative:")
print(items_not_positive.sum())

print("\nItem counts that are not whole numbers:")
print(items_not_whole.sum())

# Find orders that fail any of the item count checks
bad_item_counts = (
    invalid_item_counts | items_not_positive | items_not_whole
)

# Keep orders with bad item counts for review
bad_item_orders = cleaned_orders.loc[bad_item_counts].copy()

# Keep orders that pass the item count checks
cleaned_orders = cleaned_orders.loc[~bad_item_counts].copy()

print("\nOrders left after checking item counts:")
print(len(cleaned_orders))