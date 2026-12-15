# Sales Performance Dashboard

An end-to-end **Data Analytics & Business Intelligence** solution analyzing retail sales performance, profitability, customer demographics, payment & delivery operations, satisfaction ratings, and product returns across **2023–2024** using the compulsory `retail_customer_sales_dataset.csv` dataset.

**GitHub Repository:** https://github.com/yashvikesarwani5/Sales-Performance-Dashboard.git

---

## 1. Project Overview & Business Problem

### Business Problem
Raw retail transaction exports contain mixed date formats, duplicate transactions, inconsistent category/region spelling, corrupted discount rates, synthetic demographic outliers, and missing fulfillment records. Management lacked unified visibility into:
- Revenue and net profit contribution across **4 regions**, **16 states**, **48 cities**, and **5 product categories**.
- How **payment methods** (`Cash on Delivery`, `UPI`, `Debit Card`, `Credit Card`, `Net Banking`) and **delivery modes** (`Standard`, `Express`, `Same-Day`) affect lead times and return behavior.
- How **customer satisfaction** and **ratings** correlate with product returns (`27.27%` return rate in Low satisfaction vs. `3.98%` in High satisfaction).

### Verified Headline Metrics (`7,000` Cleaned Transactions)
- **Total Sales:** `76,731,189.27`
- **Total Cost:** `51,603,306.61`
- **Total Net Profit:** `25,127,882.66` (`32.75%` Profit Margin)
- **Total Orders:** `7,000` unique transactions (`21,068` units sold, `10,961.60` AOV)
- **Unique Customers:** `1,576` (`1,489` repeat buyers generating `98.62%` of total revenue)
- **Overall Return Rate:** `12.57%` (`880` returned orders) | **Avg Customer Rating:** `3.09 / 5.0`

---

## 2. Technology Stack

| Layer | Technology | Role in Project |
|---|---|---|
| **Data Cleaning & ETL** | Python 3.13, Pandas, NumPy, Jupyter | Profiling, deduplication, algebraic discount recovery, outlier repair, star-schema normalization |
| **Database & SQL Analytics** | Oracle SQL (`12c–23ai`), SQL\*Loader, `python-oracledb` | 5-table Kimball Star Schema DDL, constraints, indexes, 28 analytical queries, 9 BI views |
| **Business Intelligence** | Power BI Desktop (`.pbip`, TMDL, PBIR, DAX) | Semantic model, 26 DAX measures, executive theme, 5-page interactive report |
| **Reporting & Video** | `openpyxl`, Edge Headless PDF, `edge-tts`, `ffmpeg` | `13`-sheet analysis workbook, consolidated PDF report, `1920×1080` narrated MP4 demo |
| **Testing & Version Control** | `unittest`, Git & GitHub | Automated ETL, Oracle static compatibility, and Power BI schema/visual binding tests |

---

## 3. Repository Structure

```text
Sales-Performance-Dashboard/
├── data/
│   ├── raw/retail_customer_sales_dataset.csv          # Unmodified raw input (7,084 rows x 24 cols)
│   └── processed/                                     # Cleaned CSV, 5 star-schema tables, audit JSON
├── src/                                               # Modular Python ETL, validation & insight scripts
├── notebooks/01_retail_sales_eda_and_etl.ipynb        # Interactive EDA & ETL verification notebook
├── sql/                                               # Oracle DDL, SQL*Loader .ctl, loader, 28 queries, 9 views
├── powerbi/                                           # PBIP project (TMDL model, 5 PBIR pages, 26 DAX measures, screenshots)
├── docs/                                              # Data dictionary, quality report, KPIs, business insights
├── tests/                                             # Automated ETL, Oracle SQL static, and Power BI PBIR/TMDL tests
└── HCL_Career_Shaper_Final_Submission/                # Final 4 HCL Career Shaper deliverables
```

---

## 4. Data Cleaning & Financial Reconciliation

Executed via [src/clean_data.py](src/clean_data.py) and verified via [src/validate.py](src/validate.py):

1. **Standardization:** Canonicalized `Gender` (`M`/`F`/`male`/`female` → `Male`/`Female`) and `Region` (`Nort`/`Sth`/lowercase → `North`/`South`/`East`/`West`).
2. **Mixed Date Parsing & Repair:** Parsed ISO (`YYYY-MM-DD`), `DD-Mon-YYYY`, `DD/MM/YYYY`, and `MM-DD-YYYY` dates; repaired `105` missing and `15` inverted delivery dates (`Delivery_Date < Order_Date`) using `Delivery_Mode` median lead time (`6` days).
3. **Deduplication (`7,084 → 7,000`):** Removed `84` duplicate `Transaction_ID` rows (`61` exact raw duplicates + `23` formatting/casing near-duplicates).
4. **Algebraic Discount Recovery:** Recovered `70` missing and `6` out-of-range discounts (`-0.2..2.0`) via `1 - Sales / (Quantity * Unit_Price)` with `0.00` sales residual.
5. **Demographic & Rating Repair:** Repaired `140` missing and `6` impossible ages (`-12..999`) plus `245` missing and `9` synthetic income spikes (`> 300,000`) from each `Customer_ID`'s verified profile; cross-imputed `420` missing ratings and `175` missing satisfaction levels ordinally.

---

## 5. How to Run Locally

```powershell
# 1. Run Python ETL, validation, and insight generation
python -m src.download_data
python -m src.clean_data
python -m src.validate
python -m src.analyze_insights

# 2. Validate Oracle loader CSV payloads (dry run — no live DB required)
python sql/loading/02_load_data.py --dry-run

# 3. Run the automated test suite
python -m unittest discover -s tests -v
```

> **Note on Oracle SQL:** All DDL scripts, 28 analytical queries, and 9 views are statically validated for Oracle SQL syntax and 30-character identifier compliance. Live Oracle Database execution was not performed because no local Oracle instance is configured; workbook tables in `SQL_Analysis_Results.xlsx` are Python-calculated control equivalents.
