# Demo Video Script (3–5 Minutes) & Screenshot Capture Checklist

**Target Duration:** ~4 minutes (`240 seconds`)  
**Audience:** Hiring Managers, Senior Data Analysts, BI Stakeholders

---

## Part 1: 3–5 Minute Demo Video Script

### [0:00 – 0:35] 1. Project Introduction & Business Problem
> "Hi everyone, I'm Yashvi, and this is my end-to-end Data Analytics and Business Intelligence project: the **Sales Performance Dashboard**.  
> The business goal was to uncover why a multi-region retail store generating **$2.30M in revenue** across 2014–2017 was only converting **12.47%** into net profit—and specifically where margin leakage was occurring across regions, product sub-categories, and discount tiers.  
> To mirror a production analytics stack, I built this across **Python & Pandas** for ETL and reconciliation, **Oracle SQL** for star-schema warehousing and KPI views, **Power BI** with a custom TMDL semantic model and 22 DAX measures, and **Git/GitHub** for version control."

### [0:35 – 1:10] 2. Dataset Explanation & Data Cleaning (Python / Pandas)
> *(Show `README.md`, `src/clean_data.py`, and `docs/data_quality_report.md`)*  
> "I used the real 21-column **Sample Superstore** retail dataset—9,994 raw order-line rows, kept strictly unmodified in `data/raw/`.  
> During profiling in Python (`src/clean_data.py`), I uncovered five real data-quality issues:  
> 1. Windows-1252 (`cp1252`) encoding that failed UTF-8 decoding—converted cleanly to UTF-8.  
> 2. One exact duplicate transaction (`row_id=3407` for `$281.372` sales), while keeping 7 legitimate split-quantity lines on the same order/product.  
> 3. 449 East Coast ZIP codes truncated as integers—repaired via 5-digit zero-padding.  
> 4. 273 whitespace inconsistencies in product names.  
> 5. 32 `Product ID`s mapped to multiple different product names—resolved by introducing a surrogate `product_key` (`1,894` SKUs) so downstream SQL and Power BI joins never double-count revenue.  
> Every cleaned table reconciles to the penny: **9,993 rows**, **$2,296,919.49 Sales**, **$286,409.08 Profit**, **37,871 Quantity**, and **5,009 distinct orders**, verified by automated `unittest` checks."

### [1:10 – 2:00] 3. Oracle SQL Star Schema, Views & Analytics
> *(Show `sql/ddl/`, `sql/loading/02_load_data.py`, `sql/views/01_dashboard_views.sql`, and `sql/queries/06_advanced_analytics.sql`)*  
> "Next, I designed a Kimball star schema in Oracle SQL: `FACT_SALES` at order-line grain linked to `DIM_CUSTOMER`, `DIM_PRODUCT`, `DIM_GEOGRAPHY`, and `DIM_DATE` (supporting role-playing order and ship dates).  
> I created separate DDL scripts, SQL\*Loader `.ctl` files, and a `python-oracledb` loader using environment variables with zero hardcoded credentials.  
> For analytics, I authored **25 Oracle SQL queries** using CTEs, `LAG()`, `SUM() OVER()`, `ROW_NUMBER()`, `RANK()`, and `DENSE_RANK()`—plus **7 reusable Power BI views** (`VW_SALES_KPI`, `VW_MONTHLY_SALES`, `VW_TOP_10_PRODUCTS`, etc.) and a post-load reconciliation script (`01_validate_database.sql`)."

### [2:00 – 3:10] 4. Power BI Data Model, DAX & Dashboard Walkthrough
> *(Show Power BI Desktop Model View, `_Measures`, and walk through Pages 1–4)*  
> "In Power BI, the model preserves the exact star schema—4 active single-direction relationships and an inactive `ship_date_key` relationship activated via `USERELATIONSHIP`.  
> I built **22 DAX measures** in a dedicated `_Measures` table—including `Total Orders` using `DISTINCTCOUNT`, `Average Order Value`, `MoM` & `YoY` growth, `Running Total Sales`, and `Sales Contribution %` using `ALLSELECTED()`.  
> Walking through the 4 report pages:  
> - **Page 1 (Sales Overview):** Displays the 5 executive KPI cards, monthly seasonality peaking in September and Q4, and regional/category splits.  
> - **Page 2 (Product Analysis):** Highlights Top 10 revenue/profit leaders like the Canon imageCLASS 2200 Copier alongside Bottom 10 loss-makers.  
> - **Page 3 (Regional Analysis):** Maps state-by-state profitability, showing West and East driving nearly 70% of profit.  
> - **Page 4 (Customer Analysis):** Breaks down Consumer, Corporate, and Home Office segments plus our 98.5% repeat customer base. All 5 synced slicers and the Reset Filters button cross-filter dynamically."

### [3:10 – 4:00] 5. Key Business Insights & Conclusion
> *(Show `docs/business_insights.md`)*  
> "Three headline insights stand out for management:  
> 1. **The 20% Discount Cliff:** Orders with 0% discount earn a **29.51% margin** (`+$321K` profit). Above **20% discount**, margins turn deeply negative—**100% of the 933 lines discounted over 40% lost money**, destroying **$135K+ in profit** combined.  
> 2. **Furniture Margin Drag:** Furniture drives 32% of sales (`$742K`) but only **2.49% margin** (`$18.5K` profit) due to Tables losing `-$17.7K`.  
> 3. **High-Revenue Loss Traps:** Four of the Top 10 revenue products—including the Cisco EX90 videoconferencing unit—actually lose money or break even due to heavy discounting.  
> Capping routine discounts at 20% and repricing Furniture tables are immediate, data-backed levers to lift net profit. Thank you for watching!"

---

## Part 2: Screenshot Capture Checklist (Once Opened in Power BI Desktop)

Capture clean `1920x1080` PNG screenshots into `powerbi/screenshots/` and embed them in `README.md`:

- [ ] `01_sales_overview.png` — Page 1 (`Sales Overview`) with no slicers selected showing exact KPIs (`$2.30M` Sales, `$286.41K` Profit, `5,009` Orders, `$458.56` AOV, `12.47%` Margin)
- [ ] `02_product_analysis.png` — Page 2 (`Product Analysis`) showing Top 10 Sales, Top 10 Profit, Bottom 10 Loss-Making Products, and Category/Sub-Category Matrix
- [ ] `03_regional_analysis.png` — Page 3 (`Regional Analysis`) showing Regional Sales/Profitability, Top 10 States by Sales & Profit, and State-Level Performance table
- [ ] `04_customer_analysis.png` — Page 4 (`Customer Analysis`) showing Segment breakdown, Customer ranking table, and Repeat customer KPIs
- [ ] `05_data_model_view.png` — Power BI Model View showing `FACT_SALES` star schema (4 active solid lines + 1 inactive dashed `ship_date_key` line)
- [ ] `06_slicer_interaction.png` — Optional GIF or screenshot showing `Region = West` + `Category = Technology` cross-filtering live KPIs
