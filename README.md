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
│   ├── ddl/                 # Oracle SQL star schema DDL, constraints, and indexes
│   ├── loading/             # SQL*Loader .ctl files, python-oracledb loader, and instructions
│   ├── queries/             # 25 Oracle SQL analytical queries across 6 domains
│   ├── views/               # 7 reusable Power BI views (VW_*)
│   ├── validation/          # Oracle post-load reconciliation and integrity checks
│   └── documentation/       # Oracle setup guide and star-schema documentation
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

## Oracle Database Quick Setup (Phase 3)

No credentials are hardcoded; configure Oracle access via environment variables (`ORACLE_USER`, `ORACLE_PASSWORD`, `ORACLE_DSN`, plus optional `ORACLE_WALLET_DIR` and `ORACLE_WALLET_PASSWORD`).

1. **Create Star Schema Objects** (in SQLcl / SQL*Plus / SQL Developer):
   - `sql/ddl/01_create_dimensions.sql`
   - `sql/ddl/02_create_fact_table.sql`
   - `sql/ddl/03_constraints_indexes.sql`
2. **Load Cleaned Phase 2 CSVs** (from project root):
   ```powershell
   python sql/loading/02_load_data.py --dry-run
   python sql/loading/02_load_data.py
   ```
   *(Or use SQL\*Loader with `sql/loading/01_sql_loader_controls/*.ctl` — see [Load Instructions](sql/loading/03_load_instructions.md).)*
3. **Create Power BI Views & Validate Reconciliation:**
   - `sql/views/01_dashboard_views.sql`
   - `sql/validation/01_validate_database.sql`
4. **Full Guide:** See [Oracle Setup Guide](sql/documentation/oracle_setup_guide.md) and [Schema Documentation](sql/documentation/schema_documentation.md).
