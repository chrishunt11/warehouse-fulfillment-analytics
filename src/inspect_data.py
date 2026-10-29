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

# Try converting received data times into dates and times
received_times = pd.to_datetime(
    orders["ReceivedTime"],
    errors="coerce",
    utc=True
)

print("\nMissing or invalid received times:")
print(received_times.isna().sum())

# Find received times that contain a value but cannot be parsed
received_present = orders["ReceivedTime"].notna()
received_invalid = received_present & received_times.isna()

print("\nInvalid received times (excluding missing values):")
print(received_invalid.sum())

print("\nExamples of invalid received times:")
print(orders.loc[
    received_invalid,
    ["OrderID", "ReceivedTime"]
].head())

# Convert promised times into dates and times
promised_times = pd.to_datetime(
    orders["PromisedTime"],
    errors="coerce",
    utc=True
)

# Find the values that are present but cannot be converted
promised_present = orders["PromisedTime"].notna()
promised_invalid = promised_present & promised_times.isna()

print("\nInvalid promised times:")
print(promised_invalid.sum())

print("\nExamples of invalid promised times:")
print(orders.loc[
    promised_invalid,
    ["OrderID", "PromisedTime"]
].head())