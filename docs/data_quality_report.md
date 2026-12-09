# Data Quality & Reconciliation Report

## 1. Dataset Overview

- **Source File:** `data/raw/Sample - Superstore.csv` (encoding: `cp1252`)
- **Raw Shape:** 9,994 rows x 21 columns
- **Order Date Range:** 2014-01-03 to 2017-12-30
- **Ship Date Range:** 2014-01-07 to 2018-01-05
- **Unique Orders:** 5,009
- **Unique Customers:** 793
- **Unique Product IDs / SKUs:** 1,862 IDs / 1,894 distinct `(Product ID, Product Name)` combinations
- **Unique Geographies:** 632

## 2. Issues Identified & Cleaning Actions Applied

| Issue | Raw Finding | Cleaning Action Taken | Impact |
|---|---|---|---|
| **Character Encoding** | Raw CSV uses Windows-1252 (`cp1252`); UTF-8 fails on byte `0xf6` (`ö`) | Decoded with `cp1252` and exported all processed files in UTF-8 | 100% lossless character preservation |
| **Exact Business Duplicate** | 1 exact duplicate transaction excluding `Row ID`: `row_id=3407` (`order_id=US-2014-150119`, `product_id=FUR-CH-10002965`, `sales=281.372`, `qty=2`, `profit=-12.0588`) identical to `row_id=3406` | Removed exact duplicate row `row_id=3407` (kept first occurrence `3406`); retained the 7 legitimate split-quantity order lines sharing `(Order ID, Product ID)` | -1 row, -$281.3720 Sales, -2 Qty, +$12.0588 Profit |
| **Leading-Zero ZIP Truncation** | `Postal Code` stored as integer stripped leading zeros on 449 East Coast records (e.g., `6824` -> `06824`) | Cast to 5-character zero-padded string (`str.zfill(5)`) | 449 ZIP codes repaired |
| **Text Whitespace** | 273 `Product Name` records had leading/trailing or repeated internal spaces | Normalized all text fields (`strip()` + single-space collapse) | Consistent dimension grouping |
| **Product ID 1-to-Many Names** | 32 `Product ID` values map to >1 distinct `Product Name` (1,862 IDs vs. 1,894 SKUs) | Introduced integer surrogate key `product_key` on `(product_id, category, sub_category, product_name)` in `dim_product` | Prevents many-to-many join fan-out in Oracle SQL & Power BI |
| **Date Format & Calendar Gaps** | Raw dates formatted as `M/D/YYYY` strings; no calendar dimension | Parsed to `YYYY-MM-DD` and generated continuous `dim_date` (`2014-01-01` to `2018-12-31`, 1,826 rows) | Enables Power BI Time Intelligence (`YTD`, `YoY`) |
| **Nulls & Date Ordering** | 0 null cells in raw data; 0 rows with `Ship Date < Order Date` | Verified 0 nulls across all 6 output tables and `shipping_days >= 0` | 100% completeness |

## 3. Before vs. After Financial Reconciliation

| Metric | Raw Dataset | Removed Duplicate (Row 3407) | Cleaned Flat (`superstore_cleaned.csv`) | Star Schema (`fact_sales.csv`) | Star Join Verification | Status |
|---|---:|---:|---:|---:|---:|---|
| **Row Count** | 9,994 | -1 | 9,993 | 9,993 | 9,993 | PASS |
| **Total Sales ($)** | 2,297,200.8603 | -281.3720 | 2,296,919.4883 | 2,296,919.4883 | 2,296,919.4883 | PASS |
| **Total Profit ($)** | 286,397.0217 | -12.0588 | 286,409.0805 | 286,409.0805 | 286,409.0805 | PASS |
| **Total Quantity** | 37,873 | -2 | 37,871 | 37,871 | 37,871 | PASS |
| **Overall Profit Margin** | 12.47% | — | 12.47% | 12.47% | 12.47% | PASS |

## 4. Baseline Control Totals (for Oracle SQL & Power BI Cross-Check)

### By Order Year

| Year | Orders | Line Items | Quantity | Sales ($) | Profit ($) | Profit Margin |
|---|---:|---:|---:|---:|---:|---:|
| 2014 | 969 | 1,992 | 7,579 | 483,966.1261 | 49,556.0329 | 10.24% |
| 2015 | 1,038 | 2,102 | 7,979 | 470,532.5090 | 61,618.6037 | 13.10% |
| 2016 | 1,315 | 2,587 | 9,837 | 609,205.5980 | 81,795.1743 | 13.43% |
| 2017 | 1,687 | 3,312 | 12,476 | 733,215.2552 | 93,439.2696 | 12.74% |

### By Product Category

| Category | Line Items | Quantity | Sales ($) | Profit ($) | Profit Margin |
|---|---:|---:|---:|---:|---:|
| Technology | 1,847 | 6,939 | 836,154.0330 | 145,454.9481 | 17.40% |
| Furniture | 2,120 | 8,026 | 741,718.4233 | 18,463.3316 | 2.49% |
| Office Supplies | 6,026 | 22,906 | 719,047.0320 | 122,490.8008 | 17.04% |

## 5. Output Artifacts Generated

| File | Rows | Columns | Primary Key | Null Count |
|---|---:|---:|---|---:|
| `data/processed/superstore_cleaned.csv` | 9,993 | 26 | `row_id` | 0 |
| `data/processed/fact_sales.csv` | 9,993 | 18 | `sales_line_key` | 0 |
| `data/processed/dim_customer.csv` | 793 | 4 | `customer_key` | 0 |
| `data/processed/dim_product.csv` | 1,894 | 5 | `product_key` | 0 |
| `data/processed/dim_geography.csv` | 632 | 6 | `geography_key` | 0 |
| `data/processed/dim_date.csv` | 1,826 | 13 | `date_key` | 0 |
