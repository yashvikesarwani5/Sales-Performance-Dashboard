# Data Quality & Reconciliation Report

## 1. Dataset Overview

- **Source File:** `data/raw/retail_customer_sales_dataset.csv` (`utf-8`)
- **Raw Shape:** 7,084 rows x 24 columns
- **Cleaned Flat Shape:** 7,000 rows x 33 columns (`Cleaned_Retail_Customer_Sales_Dataset.csv`)
- **Order Date Range:** 2023-01-01 to 2024-12-31
- **Delivery Date Range:** 2023-01-02 to 2025-01-13
- **Unique Transactions:** 7,000
- **Unique Customers:** 1,576
- **Unique Products / Categories:** 25 products across 5 categories
- **Unique Geographies:** 48 cities across 16 states and 4 regions
- **Raw Missing Values:** Delivery_Date: 106, Age: 142, Income: 253, Discount: 71, Customer_Rating: 428, Satisfaction_Level: 179

## 2. Issues Identified & Cleaning Actions Applied

| Issue | Raw Finding | Cleaning Action Taken | Records Impacted |
|---|---|---|---:|
| **Duplicate Transactions** | 61 exact raw duplicates + 23 near-duplicates differing only in date/case formatting | Standardized casing & dates first, then deduplicated by `Transaction_ID` keeping first valid row | 84 removed |
| **Inconsistent Gender Labels** | Mixed case & codes (`M`, `F`, `male`, `female`, `MALE`, `FEMALE`) | Canonicalized to `Male` / `Female` | 267 rows |
| **Inconsistent Region Labels** | Typos & mixed casing (`east`, `west`, `WEST`, `north`, `NORTH`, `Nort`, `south`, `Sth`) | Canonicalized to `North`, `South`, `East`, `West` | 159 rows |
| **Mixed Date Formats** | Dates stored across ISO (`YYYY-MM-DD`), `DD-Mon-YYYY`, `DD/MM/YYYY`, and `MM-DD-YYYY` | Parsed explicitly to ISO `YYYY-MM-DD` and built continuous `DIM_DATE` (2023-2025, 1,096 days) | 483 Order / 469 Delivery |
| **Missing / Inverted Delivery Dates** | 105 missing `Delivery_Date` + 15 rows with `Delivery_Date < Order_Date` | Imputed using valid `Delivery_Mode` median lead time (`6` days across modes) | 120 rows |
| **Missing & Corrupted Discounts** | 70 nulls + 6 out-of-range discounts (`-0.2`, `-0.1`, `1.1`, `1.2`, `1.5`, `2.0`) | Algebraically recovered via `1 - Sales / (Quantity * Unit_Price)` (0.00 formula residual) | 76 rows |
| **Missing & Outlier Customer Ages** | 140 nulls + 6 impossible ages (`-12`, `-5`, `-1`, `150`, `180`, `999`) | Repaired using each `Customer_ID`'s verified valid age across repeat transactions | 146 rows |
| **Missing & Outlier Incomes** | 245 nulls + 9 synthetic income spikes (`> 300,000`) | Imputed from same `Customer_ID`'s valid income median (region fallback for 5 single-customer cases) | 254 rows |
| **Missing Ratings & Satisfaction** | 420 missing `Customer_Rating` + 175 missing `Satisfaction_Level` | Cross-imputed ordinally (`High=4.0`, `Medium=3.0`, `Low=2.0`; 10 dual-missing set to median `3.0` / `Medium`) | 420 / 175 |

## 3. Financial Reconciliation (Raw vs. Cleaned vs. Star Schema)

| Metric | Raw (7,084 rows) | Duplicate Rows Removed (84) | Cleaned Flat (7,000) | FACT_SALES (7,000) | Status |
|---|---:|---:|---:|---:|---|
| **Row Count** | 7,084 | -84 | 7,000 | 7,000 | EXACT MATCH |
| **Total Sales** | 77,519,271.09 | -788,081.82 | 76,731,189.27 | 76,731,189.27 | EXACT MATCH |
| **Total Cost** | 52,141,547.82 | -538,241.21 | 51,603,306.61 | 51,603,306.61 | EXACT MATCH |
| **Total Profit** | 25,377,723.27 | -249,840.61 | 25,127,882.66 | 25,127,882.66 | EXACT MATCH |
| **Total Quantity** | 21,312 | -244 | 21,068 | 21,068 | EXACT MATCH |

## 4. Yearly Control Summary

| Year | Transactions | Quantity | Total Sales | Total Cost | Total Profit | Profit Margin % |
|---:|---:|---:|---:|---:|---:|---:|
| 2023 | 3,525 | 10,617 | 38,655,639.29 | 26,146,129.98 | 12,509,509.31 | 32.36% |
| 2024 | 3,475 | 10,451 | 38,075,549.98 | 25,457,176.63 | 12,618,373.35 | 33.14% |

## 5. Product Category Control Summary

| Category | Transactions | Quantity | Total Sales | Total Profit | Profit Margin % |
|---|---:|---:|---:|---:|---:|
| Electronics | 1,975 | 5,974 | 37,639,557.39 | 12,352,219.50 | 32.82% |
| Furniture | 979 | 2,961 | 26,057,893.88 | 8,547,604.77 | 32.80% |
| Clothing | 1,533 | 4,563 | 7,781,680.39 | 2,521,027.84 | 32.40% |
| Grocery | 1,669 | 5,087 | 2,685,875.10 | 874,840.19 | 32.57% |
| Office Supplies | 844 | 2,483 | 2,566,182.51 | 832,190.36 | 32.43% |

## 6. Star Schema Table & Integrity Summary

| Table File | Rows | Columns | Primary Key | Null Count |
|---|---:|---:|---|---:|
| `Cleaned_Retail_Customer_Sales_Dataset.csv` | 7,000 | 33 | `transaction_id` | 0 |
| `fact_sales.csv` | 7,000 | 25 | `sales_line_key` | 0 |
| `dim_customer.csv` | 1,576 | 7 | `customer_key` | 0 |
| `dim_product.csv` | 25 | 3 | `product_key` | 0 |
| `dim_geography.csv` | 48 | 5 | `geography_key` | 0 |
| `dim_date.csv` | 1,096 | 13 | `date_key` | 0 |
