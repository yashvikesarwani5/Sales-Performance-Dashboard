# Oracle Database Setup Guide

This guide explains how to configure an Oracle Database instance and execute the Phase 3 SQL scripts once your database is available.

---

## 1. Choose an Oracle Environment

- **Option 1 — Oracle Database Free (Docker, fastest local setup):**
  ```powershell
  docker run -d --name oracle-free -p 1521:1521 -e ORACLE_PWD=YourStrongPass123 container-registry.oracle.com/database/free:latest
  ```
  - Default service name: `FREEPDB1` (`localhost:1521/FREEPDB1`)
- **Option 2 — Oracle Database 23ai Free / 21c XE (Windows Installer)**
- **Option 3 — Oracle Cloud Autonomous Database (Always Free Tier)** using an mTLS Wallet

---

## 2. Create a Dedicated Analytics Schema User

Connect as `SYS` or `ADMIN` and create a least-privilege schema user:

```sql
CREATE USER sales_analytics IDENTIFIED BY "ChangeMe_StrongPass123"
    DEFAULT TABLESPACE users
    TEMPORARY TABLESPACE temp
    QUOTA UNLIMITED ON users;

GRANT CREATE SESSION, CREATE TABLE, CREATE VIEW, CREATE SEQUENCE TO sales_analytics;
```

---

## 3. Configure Environment Variables (No Hardcoded Passwords)

In PowerShell (from the project root):

```powershell
$env:ORACLE_USER = "sales_analytics"
$env:ORACLE_PASSWORD = "ChangeMe_StrongPass123"
$env:ORACLE_DSN = "localhost:1521/FREEPDB1"
```

*(Optional for Autonomous DB mTLS Wallet)*:
```powershell
$env:ORACLE_WALLET_DIR = "C:\path\to\unzipped_wallet"
$env:ORACLE_WALLET_PASSWORD = "YourWalletPassword"
```

---

## 4. Execute Scripts in Exact Order

### Step 1: Create Star Schema Tables, Constraints, and Indexes
Run in **SQLcl**, **SQL*Plus**, or **Oracle SQL Developer** connected as `sales_analytics`:
1. `@sql/ddl/01_create_dimensions.sql`
2. `@sql/ddl/02_create_fact_table.sql`
3. `@sql/ddl/03_constraints_indexes.sql`

### Step 2: Load Phase 2 CSV Data
Install Python dependencies (`pip install -r requirements.txt`) and run:
```powershell
python sql/loading/02_load_data.py --dry-run
python sql/loading/02_load_data.py
```
*(Or use `sqlldr` with the control files in `sql/loading/01_sql_loader_controls/` per `sql/loading/03_load_instructions.md`.)*

### Step 3: Create Power BI Views
Run:
- `@sql/views/01_dashboard_views.sql`

### Step 4: Validate Database Integrity & Reconciliation
Run:
- `@sql/validation/01_validate_database.sql`

Verify every check returns `PASS` and zero orphan/null rows.

### Step 5: Run Analytical Queries
Execute any script in `sql/queries/`:
- `01_basic_kpis.sql`
- `02_sales_trends.sql`
- `03_product_analysis.sql`
- `04_regional_analysis.sql`
- `05_customer_analysis.sql`
- `06_advanced_analytics.sql`
