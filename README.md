# Sales Performance Dashboard

An end-to-end **Data Analytics & Business Intelligence** project analyzing retail sales performance, profitability, customer segments, shipping efficiency, and regional trends.

## Tech Stack

- **Python & Pandas** — Data ingestion, profiling, cleaning, normalization, and automated validation
- **Oracle SQL** — Relational star-schema database design (DDL), data loading, analytical views, and KPI queries
- **Power BI** — Interactive executive & operational dashboards with DAX measures
- **Git & GitHub** — Version control and reproducible analytics workflow

## Project Structure

```text
Sales-Performance-Dashboard/
├── data/
│   ├── raw/                 # Immutable raw source dataset(s)
│   └── processed/           # Cleaned, validated tables (fact & dimensions) ready for SQL & Power BI
├── docs/                    # Data dictionary, KPI definitions, ER & architecture documentation
├── notebooks/               # Exploratory Data Analysis (EDA) & data profiling notebooks
├── powerbi/                 # Power BI (.pbix / .pbit) files and dashboard assets
│   └── docs/                # DAX measure catalog, data model notes, and visual specs
├── sql/
│   ├── ddl/                 # Oracle SQL table creation, constraints, and star schema DDL
│   └── queries/             # Oracle SQL analytical views, KPI queries, and validation checks
├── src/                     # Production Python ETL, cleaning, and calculation scripts
├── tests/                   # Automated data quality and financial calculation tests
├── .gitignore
├── requirements.txt
└── README.md
```

## Workflow Roadmap

1. **Project Initialization & Dataset Selection** — Repository setup, directory structure, and dataset verification.
2. **Data Profiling & Cleaning (Python / Pandas)** — Missing values, duplicate checks, date/type standardization, outlier inspection, and star-schema table generation (`fact_sales`, `dim_customer`, `dim_product`, `dim_geography`, `dim_date`).
3. **Database & Analytical Modeling (Oracle SQL)** — Star-schema DDL, data loading scripts, integrity constraints, analytical views, and KPI verification queries.
4. **BI Dashboard & DAX Modeling (Power BI)** — Star-schema relationships, DAX measures (YoY/MoM growth, Profit Margin, AOV, Discount Impact), and multi-page interactive dashboard design.
5. **Testing & GitHub Delivery** — Cross-layer reconciliation (Python vs. Oracle SQL vs. Power BI totals) and clean commit history.
