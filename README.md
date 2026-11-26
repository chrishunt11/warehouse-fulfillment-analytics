# Warehouse Fulfillment Data Pipeline and Analytics System

## Project Overview

This project was developed for CSC 489: Experiential Learning in Computer Science at Wilmington University.

The purpose of the project is to demonstrate how raw warehouse fulfillment data can be cleaned, validated, stored, analyzed, and presented through an interactive dashboard.

The system uses approximately 25,000 synthetic warehouse order records and simulates common data-quality problems such as missing values, duplicate records, invalid timestamps, and unknown warehouse zones.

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
├── .gitignore
├── .gitattributes
└── README.md
```

**Figure 1. GitHub Repository Structure**

![GitHub Repository Structure](docs/screenshots/01_repository.png)

## Installation and Setup

The project runs locally using Python 3 and Pandas.

### Requirements

- Python 3
- Pandas
- SQLite (included with Python through sqlite3)
- Tableau Desktop or another compatible Tableau environment for viewing the dashboard

Install Pandas if necessary:

```bash
python3 -m pip install pandas
```

Open a terminal in the main project directory before running the scripts.

## Running the Data Pipeline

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

Records that fail validation are separated from accepted records.

The script also verifies that the accepted and excluded record counts equal the original number of records.

Each run creates a new timestamped folder inside `data/processed/`.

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

The script enables foreign-key enforcement and checks that the number of loaded records matches the accepted data.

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

The reporting view calculates:

- FulfillmentHours
- OnTimeFlag
- DelayedOrErrorFlag

The export process checks that the reporting record count matches the database and that order identifiers are unique.

**Figure 4. Reporting Export Results**

![Reporting Export Results](docs/screenshots/04_reporting_export.png)

### Step 4: Open the Tableau Dashboard

Open the Tableau workbook and connect or refresh its text-file data source using the selected batch's `reporting_orders.csv`.

Verify that Tableau is connected to the correct reporting file before reviewing the results.

The dashboard provides a visual summary of warehouse fulfillment performance.

## Tableau Dashboard

The dashboard displays five main performance measures:

1. **Total Orders:** Number of accepted, unique warehouse orders.
2. **Average Fulfillment Hours:** Average processing time for completed orders.
3. **On-Time Completion Percentage:** Percentage of completed orders finished within the four-hour service window.
4. **Delayed or Errored Orders:** Orders completed after their promised time or assigned an Error status.
5. **Order Volume by Zone:** Number of accepted orders processed within each warehouse zone.

The dashboard also includes a monthly delayed/error trend.

Users can filter the dashboard by warehouse zone and received-date range.

### Example Dashboard Results

The November 26, 2026 recorded Tableau refresh displayed:

| Metric | Result |
|---|---:|
| Original Records | 25,000 |
| Accepted Orders | 24,650 |
| Excluded Records | 350 |
| Average Fulfillment Hours | 2.81 |
| On-Time Completion | 85.65% |
| Delayed or Errored Orders | 3,802 |

These results represent the synthetic dataset and may change if different input data is processed or filters are applied.

**Figure 5. Completed Tableau Dashboard**

![Completed Tableau Dashboard](docs/screenshots/05_tableau_dashboard.png)

### Using the Filters

The Zone Name filter allows users to examine individual warehouse zones.

The Received Time filter allows users to analyze records within a selected date range.

These filters help users compare warehouse performance and identify trends.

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
| Python cannot import Pandas | Install Pandas using `python3 -m pip install pandas`. |
| Missing required column | Check the CSV headings against the expected fields. |
| Records excluded during cleaning | Review `excluded_orders.csv` for source rows and exclusion reasons. |
| Database already exists | Select a new cleaning batch or preserve the existing database. |
| Database file missing | Run `load_database.py` for the selected batch before exporting. |
| Reporting values appear incorrect | Check the selected batch, SQL calculations, and Tableau filters. |
| Tableau is not displaying updated data | Verify the reporting CSV path and refresh the data source. |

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

Potential improvements include additional warehouse performance measures, expanded validation rules, and improved reporting automation. These features are outside the current project scope.

## Project Limitations

This system is an academic demonstration rather than a production warehouse management system.

It does not include:

- Live warehouse data
- Real-time tracking
- User authentication
- Cloud deployment
- Direct warehouse management system integration
- Automated enterprise help-desk services

All warehouse records and performance results are simulated for educational purposes.

## Project Outcome

The project demonstrates how Python, Pandas, SQLite, SQL, and Tableau can work together to transform raw warehouse fulfillment data into useful performance information.

It also demonstrates important software development practices, including data validation, database integrity, reporting verification, documentation, version control, and maintenance planning.

## Author

Christopher Hunt

Wilmington University

CSC 489: Experiential Learning in Computer Science

Fall 2026
