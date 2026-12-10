# Warehouse Fulfillment Data Pipeline and Analytics System

## Project Overview

This project was developed for CSC 489: Experiential Learning in Computer Science at Wilmington University.

The purpose of the project is to demonstrate how raw warehouse fulfillment data can be cleaned, validated, stored, analyzed, and presented through an interactive dashboard.

The system uses 25,000 synthetic warehouse order records and simulates common data-quality problems such as missing values, duplicate records, invalid timestamps, and unknown warehouse zones.

The completed workflow uses Python, Pandas, SQLite, SQL, and Tableau to transform the raw data into useful warehouse performance information.

All data used in this project is synthetic. No actual company, customer, or employee information is included.

## Technologies Used

- Python — Data processing and automation
- Pandas — Data cleaning and validation
- SQLite — Database storage
- SQL — Reporting queries and calculations
- Tableau — Data visualization and dashboard
- Git/GitHub — Version control
- Visual Studio Code — Development environment
- macOS — Local development and execution environment

## System Workflow

The system follows this sequence:

1. Import synthetic order and zone data from CSV files.
2. Clean and validate the records using Python and Pandas.
3. Separate accepted and excluded orders.
4. Store accepted records in a SQLite database.
5. Use SQL to calculate warehouse performance fields.
6. Export the reporting data to a CSV file.
7. Load the reporting CSV into Tableau.
8. Analyze warehouse performance using the dashboard.

### Project Structure

```text
warehouse-fulfillment-analytics/
│
├── data/
│   ├── raw/
│   │   ├── orders.csv
│   │   └── zones.csv
│   │
│   └── processed/
│       └── [timestamped batch folder]/
│           ├── accepted_orders.csv
│           ├── excluded_orders.csv
│           ├── zones.csv
│           ├── warehouse.db
│           └── reporting_orders.csv
│
├── docs/
│   └── screenshots/
│       ├── 01_repository.png
│       ├── 02_data_cleaning.png
│       ├── 03_database_loading.png
│       ├── 04_reporting_export.png
│       └── 05_tableau_dashboard.png
│
├── sql/
│   └── reporting.sql
│
├── src/
│   ├── clean_data.py
│   ├── inspect_data.py
│   ├── load_database.py
│   └── export_reporting.py
│
├── tableau/
│   └── Warehouse Fulfillment Dashboard.twbx
│
├── .gitignore
├── .gitattributes
└── README.md
```

**Figure 1. GitHub Repository Structure**

![GitHub Repository Structure](docs/screenshots/01_repository.png)

## Installation and Setup

The project runs locally using Python 3 and Pandas. Development and testing were performed on a MacBook Air using Visual Studio Code.

### Requirements

- Python 3
- Pandas
- SQLite (included with Python through sqlite3)
- Tableau Desktop or another compatible Tableau environment for viewing the dashboard

Open a terminal in the main project directory.

A Python virtual environment is recommended to keep project dependencies separate from other applications.

Create a virtual environment:

```bash
python3 -m venv .venv
```

Activate the virtual environment on macOS:

```bash
source .venv/bin/activate
```

Install Pandas:

```bash
python3 -m pip install pandas
```

## Running the Data Pipeline

### Optional Step: Inspect the Raw Data

Run:

```bash
python3 src/inspect_data.py
```

This script provides an initial overview of the raw data, including:

- Number of order records
- Sample order records
- Warehouse zones
- Missing values
- Duplicate order identifiers
- Status labels
- Unknown warehouse zones
- Invalid timestamps

This step helps identify potential data-quality problems before running the cleaning process.

### Step 1: Clean the Raw Data

Run:

```bash
python3 src/clean_data.py
```

The script reads `orders.csv` and `zones.csv` from `data/raw/`.

It checks for:

- Missing required values
- Invalid order identifiers
- Duplicate records
- Unknown warehouse zones
- Invalid order statuses
- Invalid item counts
- Incorrect timestamp formats
- Incorrect promised fulfillment windows
- Completion times occurring before received times

Records that fail validation are separated from accepted records. Excluded records retain their original values, source row numbers, and exclusion reasons.

The script also verifies that the accepted and excluded record counts equal the original number of records.

Each run creates a new timestamped folder inside `data/processed/`, preserving previous processing results and leaving the original input files unchanged.

**Figure 2. Data Cleaning Results**

![Data Cleaning Results](docs/screenshots/02_data_cleaning.png)

### Step 2: Load the SQLite Database

Run:

```bash
python3 src/load_database.py
```

When prompted, enter the timestamped folder name created during the cleaning step.

The script creates a SQLite database named `warehouse.db`.

The database contains two tables:

- Orders — Stores accepted warehouse order records.
- Zones — Stores warehouse zone identifiers and names.

Each order contains a unique OrderID and references a warehouse zone through ZoneID.

The database uses primary keys, foreign keys, required fields, and validation constraints to help maintain data integrity.

The script enables foreign-key enforcement and checks that the number of loaded records matches the accepted data.

Database transactions are used to prevent incomplete database changes if an error occurs during loading.

An existing database in the selected folder will not be overwritten by this script.

**Figure 3. SQLite Database Loading**

![SQLite Database Loading](docs/screenshots/03_database_loading.png)

### Step 3: Generate the Reporting Data

Run:

```bash
python3 src/export_reporting.py
```

Enter the same timestamped folder name.

The script executes `sql/reporting.sql`, creates the `OrderReporting` view, and exports the results to `reporting_orders.csv`.

The reporting view combines order information with warehouse zone information and calculates:

- FulfillmentHours
- OnTimeFlag
- DelayedOrErrorFlag

The export process checks that the reporting record count matches the database and that order identifiers are unique.

<<<<<<< HEAD
**Figure 4. Reporting Export Results**

=======
The reporting CSV provides the connection between the SQLite database and Tableau.

**Figure 4. Reporting Export Results**

>>>>>>> 232d8643f02665847f0487a52a32ba37cd640bc2
![Reporting Export Results](docs/screenshots/04_reporting_export.png)

### Step 4: Open the Tableau Dashboard

Open the packaged Tableau workbook:

`tableau/Warehouse Fulfillment Dashboard.twbx`

To update the dashboard with a new processing batch, connect or refresh its text-file data source using the selected batch's `reporting_orders.csv`.

Verify that Tableau is connected to the correct reporting file before reviewing the results.

After refreshing, verify the performance measures and update the manually recorded refresh information and batch-level exclusion count displayed on the dashboard.

The dashboard provides a visual summary of warehouse fulfillment performance.

## Tableau Dashboard

The dashboard displays five main performance measures:

1. **Total Orders:** Number of accepted, unique warehouse orders.
2. **Average Fulfillment Hours:** Average processing time for orders with a Completed status.
3. **On-Time Completion Percentage:** Percentage of completed orders finished within or exactly at the four-hour service window.
4. **Delayed or Errored Orders:** Orders with an Error status or a Completed status with a completion time later than the promised time. Each qualifying order is counted once.
5. **Order Volume by Zone:** Number of accepted orders associated with each warehouse zone.

Rejected orders are included in total order volume but excluded from the average fulfillment time, on-time completion percentage, and delayed or errored order count.

The dashboard also includes a monthly delayed/error trend.

Users can filter the dashboard by warehouse zone and received-date range.

### Example Dashboard Results

<<<<<<< HEAD
The November 26, 2026 recorded Tableau refresh displayed:
=======
The November 26, 2026, recorded Tableau refresh displayed the following results for the synthetic 2025 reporting year.

Processing batch:

`20261126T162959188833Z`
>>>>>>> 232d8643f02665847f0487a52a32ba37cd640bc2

| Metric | Result |
|---|---:|
| Original Records | 25,000 |
| Accepted Orders | 24,650 |
| Excluded Records | 350 |
| Data Acceptance Rate | 98.6% |
| Data Exclusion Rate | 1.4% |
| Average Fulfillment Hours | 2.81 |
| On-Time Completion | 85.65% |
| Delayed or Errored Orders | 3,802 |

### Order Volume by Warehouse Zone

<<<<<<< HEAD
**Figure 5. Completed Tableau Dashboard**

=======
| Warehouse Zone | Total Orders |
|---|---:|
| Maple Zone | 8,813 |
| Cedar Zone | 7,142 |
| Willow Zone | 5,168 |
| Birch Zone | 3,527 |
| **Total** | **24,650** |

These results represent the synthetic dataset and may change if different input data is processed or dashboard filters are applied.

The original and excluded record counts represent the entire processing batch and are not affected by dashboard filters.

**Figure 5. Completed Tableau Dashboard**

>>>>>>> 232d8643f02665847f0487a52a32ba37cd640bc2
![Completed Tableau Dashboard](docs/screenshots/05_tableau_dashboard.png)

### Using the Filters

The Zone Name filter allows users to examine individual warehouse zones.

The Received Time filter allows users to analyze records within a selected date range.

These filters help users compare warehouse performance and identify trends.

<<<<<<< HEAD
=======
The dashboard uses UTC for reporting dates and times to maintain consistency with the processed data.

## Testing and Verification

Testing was performed to verify that the system could successfully process synthetic warehouse records from the original CSV files through the completed Tableau dashboard.

The November 26, 2026, processing run provided evidence of successful data cleaning, database loading, reporting export, and dashboard presentation.

### Data Cleaning Results

The cleaning process identified and excluded 350 records from the original dataset of 25,000 records.

| Exclusion Reason | Records |
|---|---:|
| Repeated order ID with different records | 100 |
| Missing required value | 75 |
| Invalid or unknown zone | 50 |
| Extra duplicate row | 50 |
| Invalid PromisedTime | 25 |
| Invalid ReceivedTime | 25 |
| Invalid CompletedTime | 25 |
| **Total Excluded Records** | **350** |

The remaining 24,650 accepted records were available for database loading and reporting.

All original records were accounted for:

```text
25,000 original records
- 350 excluded records
= 24,650 accepted records
```

### System Verification Results

| Verification | Expected Result | Actual Result | Status |
|---|---|---|---|
| Raw data import | 25,000 records | 25,000 records | PASS |
| Data cleaning | Separate valid and invalid records | 24,650 accepted and 350 excluded | PASS |
| Record reconciliation | All source records accounted for | 25,000 records accounted for | PASS |
| Database loading | Load all accepted orders | 24,650 orders | PASS |
| Warehouse zone loading | Load four warehouse zones | Four zones | PASS |
| Reporting export | Export one row per accepted order | 24,650 records | PASS |
| Dashboard order count | Match reporting record count | 24,650 orders | PASS |
| Zone order totals | Match total accepted orders | 24,650 orders | PASS |

The recorded results demonstrate that the system successfully transferred accepted records through the main processing stages without losing or duplicating orders.

### SQL and Dashboard Verification

The reporting calculations can be independently checked using the following SQL queries against the completed SQLite database.

```sql
SELECT
    COUNT(*) AS TotalOrders,
    ROUND(AVG(FulfillmentHours), 2) AS AverageFulfillmentHours,
    ROUND(AVG(OnTimeFlag) * 100, 2) AS OnTimePercentage,
    SUM(DelayedOrErrorFlag) AS DelayedOrErroredOrders
FROM OrderReporting;
```

The expected results for the documented processing batch are:

| Measure | Expected Result |
|---|---:|
| Total Orders | 24,650 |
| Average Fulfillment Hours | 2.81 |
| On-Time Completion Percentage | 85.65% |
| Delayed or Errored Orders | 3,802 |

Order volume by warehouse zone can be checked using:

```sql
SELECT
    ZoneName,
    COUNT(*) AS TotalOrders
FROM OrderReporting
GROUP BY ZoneName
ORDER BY TotalOrders DESC;
```

These queries provide a repeatable method for comparing the database calculations with the Tableau dashboard.

### Database Integrity

Database integrity is supported through:

- Primary key constraints
- Foreign key enforcement
- Required field constraints
- Positive item count requirements
- Valid order status requirements
- Parameterized SQL statements
- Transaction-based database loading
- Record count verification

SQLite also provides additional integrity checks that can be performed during future testing and maintenance:

```sql
PRAGMA integrity_check;
PRAGMA foreign_key_check;
```

## Hardware and Software Best Practices

The project incorporates several hardware and software best practices to support reliability, maintainability, efficiency, and data integrity.

- Modular Python functions separate individual processing responsibilities.
- Meaningful variable names and comments improve code readability.
- Raw input files remain unchanged during processing.
- Invalid records are documented rather than silently removed.
- Primary and foreign keys maintain database relationships.
- Parameterized SQL statements support safe database operations.
- Database transactions reduce the risk of incomplete changes.
- Timestamped processing folders preserve previous results.
- Git and GitHub provide version control.
- Synthetic data protects company, employee, and customer privacy.
- Local processing avoids unnecessary server and cloud infrastructure.
- Documentation supports repeatability, troubleshooting, and maintenance.

>>>>>>> 232d8643f02665847f0487a52a32ba37cd640bc2
## User Training

The system was developed as an individual academic project, so no actual warehouse employees were trained.

In a potential organizational implementation, warehouse managers and supervisors would receive training on interpreting the dashboard, adjusting filters, reviewing performance measures, and identifying unusual results.

A data analyst or technical user would receive additional training on running the Python scripts, reviewing excluded records, loading the database, and refreshing Tableau.

The instructions in this README provide a basic guide for those activities.

## Troubleshooting and User Support

The following problems may occur when operating the system.

| Problem | Suggested Solution |
|---|---|
| Raw CSV file missing | Verify that both files exist in `data/raw/`. |
| Python cannot import Pandas | Activate the virtual environment and install Pandas. |
| Missing required column | Check the CSV headings against the expected fields. |
| Records excluded during cleaning | Review `excluded_orders.csv` for source rows and exclusion reasons. |
| Database already exists | Select a new cleaning batch or preserve the existing database. |
| Database file missing | Run `load_database.py` for the selected batch before exporting. |
| Reporting values appear incorrect | Check the selected batch, SQL calculations, and Tableau filters. |
| Tableau is not displaying updated data | Verify the reporting CSV path and refresh the data source. |
| Tableau workbook cannot locate its data | Reconnect the workbook to the selected batch's reporting CSV. |

For this academic project, technical troubleshooting is handled by the project developer. A production implementation could use an organizational help desk to record and escalate user issues.

## Maintenance Procedures

The system was designed to support repeatable processing and future maintenance.

### Updating the Data

To process a new synthetic dataset:

1. Preserve the previous successful processing batch.
2. Replace the raw CSV input files with files following the required schema.
3. Run `clean_data.py`.
4. Review the accepted and excluded record counts.
5. Run `load_database.py` using the new batch folder.
6. Run `export_reporting.py` using the same folder.
7. Verify the generated reporting output.
8. Update the Tableau data source to the new reporting CSV.
9. Refresh the dashboard and verify the performance measures.
10. Update the manually recorded dashboard refresh information and exclusion counts.

### Version Control

Git and GitHub are used to track modifications to the project.

Changes to Python scripts, SQL queries, and documentation should be committed with meaningful descriptions.

Before modifying the working system, preserve the previous version so changes can be reviewed or reversed if necessary.

### Data Integrity and Backups

Each cleaning run creates a separate timestamped output folder.

This allows earlier processing results to remain available for review or recovery.

Database loading uses transactions and validation checks to help prevent incomplete or inconsistent data.

Existing database files are protected from accidental replacement during the database loading step.

The reporting export uses a fixed filename within each batch, so rerunning the export for an existing batch may replace its previous reporting CSV. Important outputs should be backed up before re-exporting.

### System Changes

Future changes should follow a controlled process:

1. Identify the requested change or problem.
2. Determine which scripts, database fields, or dashboard calculations would be affected.
3. Preserve the existing working version.
4. Make the necessary modification.
5. Test the change using synthetic records.
6. Compare updated results with expected SQL calculations.
7. Update documentation.
8. Commit the verified change to GitHub.

### Potential Future Improvements

Potential improvements include:

- Automating the complete processing workflow
- Expanding automated testing
- Adding additional warehouse performance measures
- Expanding data validation rules
- Automating reporting refresh information
- Improving dashboard interactivity
- Supporting larger datasets and additional warehouse zones

These improvements are outside the current project scope.

## Project Limitations

This system is an academic demonstration rather than a production warehouse management system.

It does not include:

- Live warehouse data
- Real-time tracking
- User authentication
- Cloud deployment
- Direct warehouse management system integration
- Automated enterprise help-desk services

The processing scripts are executed individually, and Tableau refresh information is updated manually.

All warehouse records and performance results are simulated for educational purposes.

## Project Outcome

The project demonstrates how Python, Pandas, SQLite, SQL, and Tableau can work together to transform raw warehouse fulfillment data into useful performance information.

The completed system successfully processed 25,000 synthetic warehouse order records, identified 350 records that failed data validation, and transferred 24,650 accepted records through database storage, SQL reporting, and dashboard visualization.

The project also demonstrates important software development practices, including data validation, database integrity, reporting verification, documentation, version control, and maintenance planning.

Completing this project provided practical experience applying the Software Development Life Cycle and combining programming, databases, data analysis, and visualization into a functional system.

## Author

Christopher Hunt

Wilmington University

CSC 489: Experiential Learning in Computer Science

Fall 2026
