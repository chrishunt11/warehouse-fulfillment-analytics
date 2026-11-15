from pathlib import Path
import sqlite3
import pandas as pd


# Find the main project folder.
project_folder = Path(__file__).resolve().parent.parent

# Ask which database run to export.
run_name = input("Paste the database run's folder name: ").strip()
run_folder = project_folder / "data" / "processed" / run_name

database_file = run_folder / "warehouse.db"
sql_file = project_folder / "sql" / "reporting.sql"
reporting_file = run_folder / "reporting_orders.csv"

# Stop if the database hasn't been created yet.
if not database_file.exists():
    raise SystemExit("The database is missing. Run load_database.py first.")

# Read the SQL we wrote.
sql_code = sql_file.read_text(encoding="utf-8")

connection = sqlite3.connect(database_file)

try:
    # Run the SQL to create the reporting view.
    connection.executescript(sql_code)

    # Read the view into a table we can export.
    reporting = pd.read_sql_query(
        "SELECT * FROM OrderReporting ORDER BY OrderID",
        connection,
    )

    # Check that joining the tables didn't lose or repeat orders.
    order_count = connection.execute(
        "SELECT COUNT(*) FROM Orders"
    ).fetchone()[0]

    if len(reporting) != order_count:
        raise ValueError("The reporting count doesn't match the orders.")

    if reporting["OrderID"].duplicated().any():
        raise ValueError("The reporting results have repeated order IDs.")

    # Save the reporting data for Tableau.
    reporting.to_csv(reporting_file, index=False)

finally:
    # Close the database even if something goes wrong.
    connection.close()

print("\nReporting export finished.")
print("Orders exported:", len(reporting))
print("\nFirst five orders:")
print(reporting.head().to_string(index=False))
print("\nFile saved to:", reporting_file)