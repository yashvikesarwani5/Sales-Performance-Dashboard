# Sales Performance Dashboard

An end-to-end **Data Analytics & Business Intelligence** solution analyzing US retail sales performance, profitability drivers, discount erosion, regional performance, and customer retention across 2014–2017.

---

## 1. Project Overview & Business Problem

### Business Problem
A multi-region US retail business generated **$2.30M in net sales** across 5,009 orders between 2014 and 2017, yet achieved only a **12.47% overall profit margin** ($286.41K net profit), with **1,870 unprofitable order lines**. Management lacked unified visibility into:
- Which product sub-categories and SKUs drive high revenue but destroy margin.
- How promotional discounting affects unit profitability across regions and states.
- Regional profit disparities and shipping lead-time performance.

### Objectives
1. Build a **reproducible, zero-synthetic-data Python ETL pipeline** that audits, cleans, normalizes, and mathematically reconciles raw retail data.
2. Design a **Kimball Star Schema in Oracle SQL** with full DDL, SQL\*Loader / `python-oracledb` loaders, **25 analytical queries**, **7 reusable Power BI views**, and post-load reconciliation tests.
3. Deliver a **Power BI Project (`.pbip`)** featuring a TMDL star-schema semantic model, **22 DAX measures**, custom executive theme, and a 4-page interactive dashboard blueprint.
4. Surface **data-backed executive recommendations** to eliminate margin leakage.

---

## 2. Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Data Ingestion & Cleaning** | Python 3.13, Pandas 3.1, NumPy 2.5 | Profiling, encoding repair, deduplication, star-schema normalization, reconciliation |
| **Database & SQL Analytics** | Oracle SQL (12c–23ai), SQL\*Loader, `python-oracledb` | Star-schema DDL, constraints/indexes, ETL loaders, 25 KPI/window queries, 7 BI views |
| **Business Intelligence** | Power BI (`.pbip`, TMDL, PBIR, DAX, Power Query M) | Semantic model, 22 DAX measures, executive theme JSON, 4-page interactive design |
| **Quality & Version Control** | `unittest`, Git & GitHub | Automated reconciliation/SQL/DAX tests and clean milestone commit history |

---

## 3. Dataset Source

- **Dataset:** Sample Superstore Retail Sales Dataset (`data/raw/Sample - Superstore.csv`)
- **Raw Volume:** `9,994` rows × `21` columns (`2014-01-03` to `2017-12-30` order dates; `2014-01-07` to `2018-01-05` ship dates)
- **Provenance & Checksum:** Tracked in [docs/data_source.md](docs/data_source.md) (SHA-256 verified; raw CSV kept strictly unmodified)

---

## 4. Architecture & Star Schema Diagram

```mermaid
flowchart LR
    A["Raw CSV (cp1252, 9,994 rows)"] --> B["Python ETL (src/clean_data.py)"]
    B --> C["Processed Star Schema CSVs (data/processed/)"]
    C --> D["Validation & Audit (src/validate.py)"]
    C --> E["Oracle SQL Loader (sql/loading/)"]
    E --> F["Oracle Star Schema + 7 Views (sql/views/)"]
    C --> G["Power BI Semantic Model (.pbip / TMDL)"]
    F -. "Optional Live Switch" .-> G
    G --> H["4-Page Interactive Power BI Dashboard"]
```

### Star Schema (`ER Diagram`)

```mermaid
erDiagram
    FACT_SALES {
        number sales_line_key PK
        number row_id UK
        string order_id
        number order_date_key FK
        number ship_date_key FK
        string ship_mode
        number customer_key FK
        number product_key FK
        number geography_key FK
        number sales
        number quantity
        number discount
        number profit
        number shipping_days
    }
    DIM_CUSTOMER {
        number customer_key PK
        string customer_id UK
        string customer_name
        string segment
    }
    DIM_PRODUCT {
        number product_key PK
        string product_id
        string category
        string sub_category
        string product_name
    }
    DIM_GEOGRAPHY {
        number geography_key PK
        string country
        string region
        string state
        string city
        string postal_code
    }
    DIM_DATE {
        number date_key PK
        date full_date UK
        number year
        number quarter
        number month_num
        string year_month
    }
    DIM_CUSTOMER ||--o{ FACT_SALES : "customer_key"
    DIM_PRODUCT  ||--o{ FACT_SALES : "product_key"
    DIM_GEOGRAPHY ||--o{ FACT_SALES : "geography_key"
    DIM_DATE ||--o{ FACT_SALES : "order_date_key (active)"
    DIM_DATE ||--o{ FACT_SALES : "ship_date_key (inactive)"
```

---

## 5. Data Cleaning & Financial Reconciliation

Executed via [src/clean_data.py](src/clean_data.py) and audited in [docs/data_quality_report.md](docs/data_quality_report.md):

1. **Encoding Standardization:** Decoded raw `cp1252` cleanly and exported UTF-8 artifacts.
2. **Exact Business Deduplication:** Removed 1 exact duplicate transaction (`row_id=3407` on `US-2014-150119`, `-$281.3720` sales, `-2` qty, `+$12.0588` profit impact) while retaining all 7 legitimate split-quantity order lines sharing `(Order ID, Product ID)`.
3. **ZIP Code Repair:** Zero-padded `449` integer-truncated East Coast postal codes back to 5-character strings (e.g., `6824` → `06824`).
4. **Whitespace Normalization:** Cleaned `273` product name whitespace anomalies.
5. **Surrogate Key Resolution:** Assigned `product_key` (`1,894` SKUs) to resolve `32` `Product ID`s mapped to multiple product names, preventing many-to-many join inflation.
6. **Continuous Calendar Dimension:** Built `dim_date.csv` (`2014-01-01` to `2018-12-31`, `1,826` rows) for DAX Time Intelligence.

| Metric | Raw Dataset | Cleaned Flat & `FACT_SALES` | Status |
|---|---:|---:|---|
| **Row Count** | `9,994` | `9,993` | Reconciled |
| **Total Sales ($)** | `2,297,200.8603` | `2,296,919.4883` | Reconciled |
| **Total Profit ($)** | `286,397.0217` | `286,409.0805` | Reconciled |
| **Total Quantity** | `37,873` | `37,871` | Reconciled |
| **Distinct Orders** | `5,009` | `5,009` | Reconciled |

---

## 6. Database Schema & SQL Analysis (Oracle SQL)

- **DDL (`sql/ddl/`):** [01_create_dimensions.sql](sql/ddl/01_create_dimensions.sql), [02_create_fact_table.sql](sql/ddl/02_create_fact_table.sql), [03_constraints_indexes.sql](sql/ddl/03_constraints_indexes.sql)
- **Data Loading (`sql/loading/`):** 5 SQL\*Loader `.ctl` control files + environment-variable-driven [02_load_data.py](sql/loading/02_load_data.py)
- **25 Analytical Queries (`sql/queries/`):** Core KPIs, MoM/YoY growth (`LAG()`), cumulative running totals (`SUM() OVER()`), Top 10 / Bottom 10 products (`ROW_NUMBER()`, `RANK()`, `DENSE_RANK()`), regional contribution, customer ranking, shipping SLA, discount-band margin erosion, and Pareto 80/20 ABC analysis
- **7 Power BI Views (`sql/views/01_dashboard_views.sql`):** `VW_SALES_KPI`, `VW_MONTHLY_SALES`, `VW_TOP_10_PRODUCTS`, `VW_REGIONAL_SALES`, `VW_CATEGORY_SALES`, `VW_CUSTOMER_PERFORMANCE`, `VW_SHIPPING_ANALYSIS`
- **Post-Load Validation:** [sql/validation/01_validate_database.sql](sql/validation/01_validate_database.sql)

---

## 7. KPI Definitions & Power BI Dashboard

- **KPI Governance:** Full SQL + DAX formulas documented in [docs/kpi_definitions.md](docs/kpi_definitions.md).
- **Power BI Project:** [powerbi/Sales_Performance_Dashboard.pbip](powerbi/Sales_Performance_Dashboard.pbip) (TMDL semantic model + 22 DAX measures in [measures.dax](powerbi/dax/measures.dax) + executive theme in [sales_theme.json](powerbi/theme/sales_theme.json)).
- **5 Dashboard Pages & 58 PBIR Visuals:** `Sales Overview` (16 visuals), `Product Analysis` (14 visuals), `Regional Analysis` (13 visuals), `Customer Analysis` (14 visuals), and `Order Tooltip` (1 multi-row card tooltip page), with 5 synced slicers, `pageNavigator`, and `BookmarkResetFilters` across Pages 1–4.

### Dashboard Screenshots
Power BI Desktop is not installed in the build environment, so visual rendering and `.pbix` export remain a final local step (see [Power BI Setup Guide](powerbi/docs/powerbi_setup_guide.md) and [Screenshot Capture Checklist](docs/demo_video_script.md#part-2-screenshot-capture-checklist-once-opened-in-power-bi-desktop)):
- *Pending capture:* `Sales Overview`, `Product Analysis`, `Regional Analysis`, `Customer Analysis`, and `Data Model View`.

---

## 8. Key Business Insights

Full findings are documented in [docs/business_insights.md](docs/business_insights.md):

- **The 20% Discount Cliff:** Order lines with `0%` discount yield a **29.51% profit margin** (`+$320,987.60`). Discounts `21–40%` lose `-$35,805.41` (`90.20%` loss rate), and discounts **`>40%` lose money on 100% of lines** (`-$99,558.59`), totaling **`-$135,364.00`** in profit erosion.
- **Best Region:** **West** leads with `$725,457.82` sales (`31.58%` share) and `$108,418.45` profit (`14.94%` margin). **Central** lags at `7.92%` margin due to heavy losses in **Texas** (`-$25,729.36`) and **Illinois** (`-$12,607.89`).
- **Best Category vs. Margin Drag:** **Technology** leads profit at `$145,454.95` (`17.40%` margin), whereas **Furniture** generates `$741,718.42` revenue (`32.29%`) for only `$18,463.33` profit (`2.49%` margin) due to **Tables** (`-$17,725.48`).
- **Seasonality:** **November** (`$352,461.07`), **December** (`$325,293.50`), and **September** (`$307,649.95`) drive **42.9%** of all revenue.

---

## 9. Installation & Execution Steps

```powershell
# 1. Clone and install dependencies
git clone <your-repo-url>
cd Sales-Performance-Dashboard
pip install -r requirements.txt

# 2. Run Python ETL cleaning, reconciliation, and insights
python -m src.download_data
python -m src.clean_data
python -m src.validate
python -m src.analyze_insights

# 3. Run automated test suite (ETL + static Oracle SQL + PBIP/DAX verification)
python -m unittest discover -s tests -v

# 4. (When Oracle DB is configured) Load star schema via environment variables
$env:ORACLE_USER = "sales_analytics"
$env:ORACLE_PASSWORD = "<your_password>"
$env:ORACLE_DSN = "localhost:1521/FREEPDB1"
python sql/loading/02_load_data.py --dry-run
python sql/loading/02_load_data.py
```

For Power BI Desktop setup and `.pbix` export, follow [powerbi/docs/powerbi_setup_guide.md](powerbi/docs/powerbi_setup_guide.md).  
For the demo walkthrough, see [docs/demo_video_script.md](docs/demo_video_script.md).

---

## 10. Project Structure

```text
Sales-Performance-Dashboard/
├── data/
│   ├── raw/                     # Immutable raw Sample - Superstore.csv
│   └── processed/               # Cleaned flat + star-schema CSVs & reconciliation JSON
├── docs/                        # Data quality, KPI definitions, business insights, demo script
├── powerbi/
│   ├── Sales_Performance_Dashboard.pbip
│   ├── Sales_Performance_Dashboard.SemanticModel/   # TMDL star schema + 22 DAX measures
│   ├── Sales_Performance_Dashboard.Report/          # PBIR 5-page report (58 visuals + bookmark) + theme
│   ├── dax/                     # Standalone measures.dax catalog
│   ├── theme/                   # Corporate Navy/Teal theme JSON
│   └── docs/                    # Data model, dashboard design, and setup guide
├── sql/
│   ├── ddl/                     # Oracle tables, constraints, and indexes
│   ├── loading/                 # SQL*Loader .ctl files + python-oracledb loader
│   ├── queries/                 # 25 analytical SQL queries
│   ├── views/                   # 7 reusable Power BI views
│   ├── validation/              # Post-load reconciliation script
│   └── documentation/           # Oracle setup & schema guides
├── src/                         # Python ingestion, cleaning, validation, and insights
└── tests/                       # Automated unit & static validation tests
```

---

## 11. Future Scope

- Switch Power BI Power Query M partitions from CSVs to the live Oracle `VW_*` views once an Oracle instance is provisioned.
- Add automated GitHub Actions CI running `src.clean_data`, `src.validate`, and `unittest` on every pull request.
- Extend `src/` with a margin-simulation module modeling the profit uplift of capping discounts at 20%.
