from pathlib import Path
import sqlite3
import pandas as pd


# Find the project folder.
project_folder = Path(__file__).resolve().parent.parent

# Ask which cleaning run to use.
run_name = input("Paste the cleaning run's folder name: ").strip()
run_folder = project_folder / "data" / "processed" / run_name

# Check that the cleaned files are available.
if not (
    (run_folder / "accepted_orders.csv").is_file()
    and (run_folder / "zones.csv").is_file()
):
    raise SystemExit("Cleaned files were not found. Check the folder name.")

# Read the cleaned files.
orders = pd.read_csv(run_folder / "accepted_orders.csv")
zones = pd.read_csv(run_folder / "zones.csv")

# Choose where the database will be saved.
database_file = run_folder / "warehouse.db"

# Stop instead of overwriting an existing database.
if database_file.exists():
    raise SystemExit("This folder already has a database.")

if orders.empty or len(zones) != 4:
    raise ValueError("We need accepted orders and four zones.")

# Open the database.
connection = sqlite3.connect(database_file)

# Require each order to have a zone from the Zones table.
connection.execute("PRAGMA foreign_keys = ON")

try:
    # Keep all changes together until we are ready to save.
    connection.execute("BEGIN")

    # Create the zones table.
    connection.execute("""
        CREATE TABLE Zones (
            ZoneID INTEGER PRIMARY KEY NOT NULL
                CHECK (ZoneID > 0),

            ZoneName TEXT NOT NULL UNIQUE
                CHECK (length(trim(ZoneName)) > 0)
        )
    """)

    # Create the orders table.
    connection.execute("""
        CREATE TABLE Orders (
            OrderID INTEGER PRIMARY KEY NOT NULL
                CHECK (OrderID > 0),

            ZoneID INTEGER NOT NULL,

            ItemCount INTEGER NOT NULL
                CHECK (
                    typeof(ItemCount) = 'integer'
                    AND ItemCount > 0
                ),

            ReceivedTime TEXT NOT NULL,
            PromisedTime TEXT NOT NULL,
            CompletedTime TEXT NOT NULL,

            Status TEXT NOT NULL
                CHECK (Status IN ('Completed', 'Rejected', 'Error')),

            FOREIGN KEY (ZoneID) REFERENCES Zones(ZoneID)
        )
    """)

    # Load the zones first.
    connection.executemany(
        "INSERT INTO Zones (ZoneID, ZoneName) VALUES (?, ?)",
        zones[["ZoneID", "ZoneName"]].itertuples(index=False, name=None),
    )

    # Put the order columns in the right order.
    order_columns = [
        "OrderID",
        "ZoneID",
        "ItemCount",
        "ReceivedTime",
        "PromisedTime",
        "CompletedTime",
        "Status",
    ]

    # Load the orders.
    connection.executemany(
        """
        INSERT INTO Orders (
            OrderID, ZoneID, ItemCount, ReceivedTime,
            PromisedTime, CompletedTime, Status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        orders[order_columns].itertuples(index=False, name=None),
    )

    # Count the records in each table.
    order_count = connection.execute(
        "SELECT COUNT(*) FROM Orders"
    ).fetchone()[0]

    zone_count = connection.execute(
        "SELECT COUNT(*) FROM Zones"
    ).fetchone()[0]

    # Make sure all records were loaded.
    if order_count != len(orders) or zone_count != len(zones):
        raise ValueError("The database counts do not match the files.")

    # Save the changes.
    connection.commit()

except Exception:
    # If loading fails, remove this unfinished database.
    connection.rollback()
    connection.close()
    database_file.unlink()
    raise

else:
    connection.close()

    print("\nDatabase loading finished.")
    print("Orders loaded:", order_count)
    print("Zones loaded:", zone_count)
    print("Database saved to:", database_file)