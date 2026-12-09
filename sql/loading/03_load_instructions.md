# Oracle Data Loading Instructions

This folder supports two repeatable ways to load the Phase 2 CSV files from `data/processed/` into Oracle Database:

- **Option A (Recommended):** `02_load_data.py` using `python-oracledb` (works without Oracle Instant Client in thin mode).
- **Option B (Enterprise CLI):** `sqlldr` using the `.ctl` control files in `sql/loading/01_sql_loader_controls/`.

---

## Prerequisites

1. Run the DDL scripts in order before loading any data:
   1. `sql/ddl/01_create_dimensions.sql`
   2. `sql/ddl/02_create_fact_table.sql`
   3. `sql/ddl/03_constraints_indexes.sql` *(Note: if loading via SQL*Loader with `TRUNCATE`, disable or defer FK constraints on `FACT_SALES` before truncating dimensions, or load dimensions first and re-enable FKs afterward).*

2. Ensure Phase 2 processed CSVs exist in `data/processed/`:
   - `dim_customer.csv` (`793` rows)
   - `dim_product.csv` (`1,894` rows)
   - `dim_geography.csv` (`632` rows)
   - `dim_date.csv` (`1,826` rows)
   - `fact_sales.csv` (`9,993` rows)

---

## Option A: Python Loader (`python-oracledb`)

1. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
2. Set environment variables (never hardcode credentials in scripts or commit `.env`):
   ```powershell
   $env:ORACLE_USER = "sales_analytics"
   $env:ORACLE_PASSWORD = "your_secure_password"
   $env:ORACLE_DSN = "localhost:1521/FREEPDB1"
   ```
   For Oracle Autonomous Database (mTLS wallet), also set:
   ```powershell
   $env:ORACLE_WALLET_DIR = "C:\path\to\wallet"
   $env:ORACLE_WALLET_PASSWORD = "your_wallet_password"
   ```
3. Run a dry-run check first, then load:
   ```powershell
   python sql/loading/02_load_data.py --dry-run
   python sql/loading/02_load_data.py
   ```

---

## Option B: SQL*Loader (`sqlldr`)

Run from the **project root** (`Sales-Performance-Dashboard/`) in strict parent-before-child order so Foreign Keys validate cleanly:

```powershell
# If reloading into an existing schema with FK constraints active, disable FKs first:
# ALTER TABLE FACT_SALES DISABLE CONSTRAINT FK_FACT_ORDER_DATE; (etc.)

sqlldr userid="$env:ORACLE_USER/$env:ORACLE_PASSWORD@$env:ORACLE_DSN" control=sql/loading/01_sql_loader_controls/dim_customer.ctl  log=dim_customer.log  bad=dim_customer.bad
sqlldr userid="$env:ORACLE_USER/$env:ORACLE_PASSWORD@$env:ORACLE_DSN" control=sql/loading/01_sql_loader_controls/dim_product.ctl   log=dim_product.log   bad=dim_product.bad
sqlldr userid="$env:ORACLE_USER/$env:ORACLE_PASSWORD@$env:ORACLE_DSN" control=sql/loading/01_sql_loader_controls/dim_geography.ctl log=dim_geography.log bad=dim_geography.bad
sqlldr userid="$env:ORACLE_USER/$env:ORACLE_PASSWORD@$env:ORACLE_DSN" control=sql/loading/01_sql_loader_controls/dim_date.ctl      log=dim_date.log      bad=dim_date.bad
sqlldr userid="$env:ORACLE_USER/$env:ORACLE_PASSWORD@$env:ORACLE_DSN" control=sql/loading/01_sql_loader_controls/fact_sales.ctl    log=fact_sales.log    bad=fact_sales.bad
```

> **Note:** Check `.log` files after execution and verify `0` rows rejected in `.bad` files. `.log` and `.bad` files are excluded from Git via `.gitignore`.
