from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


ORDER_COLUMNS = [
    "OrderID",
    "ZoneID",
    "ItemCount",
    "ReceivedTime",
    "PromisedTime",
    "CompletedTime",
    "Status",
]

ZONE_COLUMNS = ["ZoneID", "ZoneName"]

ALLOWED_STATUSES = ["Completed", "Rejected", "Error"]

TIME_COLUMNS = ["ReceivedTime", "PromisedTime", "CompletedTime"]

TIME_FORMAT = "%Y-%m-%dT%H:%M:%SZ"


def read_files(project_folder):
    """Read the raw files without changing their values."""

    raw_folder = project_folder / "data" / "raw"

    # Read everything as text so we can check it ourselves.
    orders = pd.read_csv(
        raw_folder / "orders.csv",
        dtype="string",
        keep_default_na=False,
    )

    zones = pd.read_csv(
        raw_folder / "zones.csv",
        dtype="string",
        keep_default_na=False,
    )

    return orders, zones


def check_columns(data, required_columns, filename):
    """Stop if a file is missing a required column."""

    missing_columns = []

    for column in required_columns:
        if column not in data.columns:
            missing_columns.append(column)

    if missing_columns:
        raise ValueError(
            f"{filename} is missing these columns: {missing_columns}"
        )


def check_zones(zones):
    """Check the zone list before using it to check orders."""

    zones = zones[ZONE_COLUMNS].copy()

    for column in ZONE_COLUMNS:
        zones[column] = zones[column].str.strip()

    if len(zones) != 4:
        raise ValueError("The zones file must contain four zones.")

    if zones.eq("").any().any():
        raise ValueError("The zones file has a missing value.")

    zone_ids = pd.to_numeric(zones["ZoneID"], errors="coerce")

    bad_zone_ids = (
        zone_ids.isna()
        | (zone_ids <= 0)
        | (zone_ids % 1 != 0)
    )

    if bad_zone_ids.any():
        raise ValueError("Zone IDs must be positive whole numbers.")

    zones["ZoneID"] = zone_ids.astype("int64")

    if zones["ZoneID"].duplicated().any():
        raise ValueError("The zones file has repeated zone IDs.")

    if zones["ZoneName"].duplicated().any():
        raise ValueError("The zones file has repeated zone names.")

    return zones


def set_aside(orders, flagged_rows, reason, raw_orders, review_parts):
    """Keep the original flagged rows and return the remaining orders."""

    flagged_rows = flagged_rows.fillna(False)

    # Use the original values in the review file.
    row_numbers = orders.index[flagged_rows]
    review_orders = raw_orders.loc[row_numbers, ORDER_COLUMNS].copy()

    if not review_orders.empty:
        # Row 1 contains the CSV headings, so the first record is row 2.
        review_orders.insert(
            0,
            "SourceRow",
            review_orders.index + 2,
        )

        review_orders["Reason"] = reason
        review_parts.append(review_orders)

    return orders.loc[~flagged_rows].copy()


def clean_statuses(orders):
    """Remove extra spaces and fix status capitalization."""

    orders = orders.copy()

    # Treat empty text and spaces as missing values.
    for column in ORDER_COLUMNS:
        orders[column] = orders[column].str.strip()

    orders = orders.replace("", pd.NA)

    orders["Status"] = orders["Status"].str.capitalize()

    return orders


def check_duplicates(orders, raw_orders, review_parts):
    """Keep one exact copy before checking the remaining records."""

    # Check the original fields before changing their values.
    duplicate_rows = orders.duplicated(subset=ORDER_COLUMNS)

    orders = set_aside(
        orders,
        duplicate_rows,
        "Extra duplicate row",
        raw_orders,
        review_parts,
    )

    return orders


def check_order_ids(orders, raw_orders, review_parts):
    """Check order IDs and set aside every remaining repeated ID."""

    order_ids = pd.to_numeric(orders["OrderID"], errors="coerce")

    bad_order_ids = (
        order_ids.isna()
        | (order_ids <= 0)
        | (order_ids % 1 != 0)
    )

    orders = set_aside(
        orders,
        bad_order_ids,
        "Missing or invalid order ID",
        raw_orders,
        review_parts,
    )

    orders["OrderID"] = order_ids.loc[orders.index].astype("int64")

    # Do not choose between different records with the same ID.
    repeated_ids = orders["OrderID"].duplicated(keep=False)

    orders = set_aside(
        orders,
        repeated_ids,
        "Repeated order ID with different records",
        raw_orders,
        review_parts,
    )

    return orders


def check_order_values(orders, zones, raw_orders, review_parts):
    """Check required values, zones, statuses, and item counts."""

    missing_values = orders.isna().any(axis=1)

    orders = set_aside(
        orders,
        missing_values,
        "Missing required value",
        raw_orders,
        review_parts,
    )

    zone_ids = pd.to_numeric(orders["ZoneID"], errors="coerce")

    bad_zones = (
        zone_ids.isna()
        | (zone_ids <= 0)
        | (zone_ids % 1 != 0)
        | ~zone_ids.isin(zones["ZoneID"])
    )

    orders = set_aside(
        orders,
        bad_zones,
        "Invalid or unknown zone",
        raw_orders,
        review_parts,
    )

    orders["ZoneID"] = zone_ids.loc[orders.index].astype("int64")

    unknown_statuses = ~orders["Status"].isin(ALLOWED_STATUSES)

    orders = set_aside(
        orders,
        unknown_statuses,
        "Unknown status",
        raw_orders,
        review_parts,
    )

    item_counts = pd.to_numeric(orders["ItemCount"], errors="coerce")

    bad_item_counts = (
        item_counts.isna()
        | (item_counts <= 0)
        | (item_counts % 1 != 0)
    )

    orders = set_aside(
        orders,
        bad_item_counts,
        "Item count must be a positive whole number",
        raw_orders,
        review_parts,
    )

    orders["ItemCount"] = item_counts.loc[orders.index].astype("int64")

    return orders


def check_times(orders, raw_orders, review_parts):
    """Check the timestamps and the four-hour promised window."""

    for column in TIME_COLUMNS:
        # Require the timestamp format from the Design paper.
        correct_format = orders[column].str.fullmatch(
            r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z",
            na=False,
        )

        converted_times = pd.to_datetime(
            orders[column],
            format=TIME_FORMAT,
            errors="coerce",
            utc=True,
        )

        invalid_times = ~correct_format | converted_times.isna()

        orders = set_aside(
            orders,
            invalid_times,
            f"Invalid {column}",
            raw_orders,
            review_parts,
        )

        orders[column] = converted_times.loc[orders.index]

    promised_window = orders["PromisedTime"] - orders["ReceivedTime"]
    wrong_window = promised_window != pd.Timedelta(hours=4)

    orders = set_aside(
        orders,
        wrong_window,
        "Promised time is not four hours after received time",
        raw_orders,
        review_parts,
    )

    finished_too_early = orders["CompletedTime"] < orders["ReceivedTime"]

    orders = set_aside(
        orders,
        finished_too_early,
        "Completed time is before received time",
        raw_orders,
        review_parts,
    )

    # Late orders are valid records, so we keep them.
    # SQL will calculate fulfillment hours and delay flags later.

    return orders


def combine_review_orders(review_parts):
    """Combine all excluded records into one review table."""

    if not review_parts:
        return pd.DataFrame(
            columns=["SourceRow"] + ORDER_COLUMNS + ["Reason"]
        )

    review_orders = pd.concat(review_parts, ignore_index=True)

    return review_orders.sort_values("SourceRow")


def check_results(raw_orders, cleaned_orders, review_orders):
    """Make sure every original record is accounted for."""

    input_count = len(raw_orders)
    accepted_count = len(cleaned_orders)
    excluded_count = len(review_orders)

    if accepted_count + excluded_count != input_count:
        raise ValueError("The accepted and excluded counts do not add up.")

    accepted_rows = set(cleaned_orders.index + 2)
    excluded_rows = set(review_orders["SourceRow"])
    original_rows = set(raw_orders.index + 2)

    if review_orders["SourceRow"].duplicated().any():
        raise ValueError("A source row was recorded as excluded more than once.")

    if accepted_rows.intersection(excluded_rows):
        raise ValueError("A source row appears in both results.")

    if accepted_rows.union(excluded_rows) != original_rows:
        raise ValueError("Some source rows are missing from the results.")

    if cleaned_orders.empty:
        raise ValueError("No valid orders remain. No results were saved.")


def save_results(project_folder, cleaned_orders, zones, review_orders):
    """Save this run in its own folder."""

    run_name = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    output_folder = project_folder / "data" / "processed" / run_name
    output_folder.mkdir(parents=True, exist_ok=False)

    orders_to_save = cleaned_orders[ORDER_COLUMNS].copy()

    # Save timestamps in the format required by the Design paper.
    for column in TIME_COLUMNS:
        orders_to_save[column] = orders_to_save[column].dt.strftime(
            TIME_FORMAT
        )

    orders_to_save.to_csv(
        output_folder / "accepted_orders.csv",
        index=False,
    )

    zones.to_csv(
        output_folder / "zones.csv",
        index=False,
    )

    review_orders.to_csv(
        output_folder / "excluded_orders.csv",
        index=False,
    )

    return output_folder


def main():
    """Run the cleaning steps in order."""

    project_folder = Path(__file__).resolve().parent.parent

    raw_orders, zones = read_files(project_folder)

    check_columns(raw_orders, ORDER_COLUMNS, "orders.csv")
    check_columns(zones, ZONE_COLUMNS, "zones.csv")
    zones = check_zones(zones)

    cleaned_orders = raw_orders[ORDER_COLUMNS].copy()
    review_parts = []

    cleaned_orders = check_duplicates(
        cleaned_orders,
        raw_orders,
        review_parts,
    )

    cleaned_orders = clean_statuses(cleaned_orders)

    cleaned_orders = check_order_ids(
        cleaned_orders,
        raw_orders,
        review_parts,
    )

    cleaned_orders = check_order_values(
        cleaned_orders,
        zones,
        raw_orders,
        review_parts,
    )

    cleaned_orders = check_times(
        cleaned_orders,
        raw_orders,
        review_parts,
    )

    review_orders = combine_review_orders(review_parts)

    check_results(raw_orders, cleaned_orders, review_orders)

    output_folder = save_results(
        project_folder,
        cleaned_orders,
        zones,
        review_orders,
    )

    print("\nCleaning finished.")
    print("Original orders:", len(raw_orders))
    print("Accepted orders:", len(cleaned_orders))
    print("Excluded orders:", len(review_orders))

    print("\nReasons orders were excluded:")
    print(review_orders["Reason"].value_counts())

    print("\nFiles saved to:")
    print(output_folder)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, pd.errors.ParserError) as error:
        print(f"\nCleaning stopped: {error}")
        raise SystemExit(1)