# Oracle Star Schema Documentation

## 1. Architecture Overview

The database implements a **Kimball-style Star Schema** optimized for Oracle SQL analytics and Power BI DirectQuery/Import modeling:

```text
                  +------------------+
                  |   DIM_CUSTOMER   |
                  | PK: CUSTOMER_KEY |
                  +--------+---------+
                           | 1:N
+------------------+       |       +-------------------+
|   DIM_PRODUCT    | 1:N   v   1:N |   DIM_GEOGRAPHY   |
| PK: PRODUCT_KEY  +--> FACT_SALES <--+ PK: GEOGRAPHY_KEY |
+------------------+       ^       +-------------------+
                           | N:1 (Order & Ship Dates)
                  +--------+---------+
                  |     DIM_DATE     |
                  |   PK: DATE_KEY   |
                  +------------------+
```

## 2. Table Specifications

| Table | Type | Rows | Primary Key | Natural / Unique Key | Role |
|---|---|---:|---|---|---|
| `FACT_SALES` | Fact | 9,993 | `SALES_LINE_KEY` | `ROW_ID` | Order line-item transactions, measures (`SALES`, `PROFIT`, `QUANTITY`, `DISCOUNT`), and derived metrics |
| `DIM_CUSTOMER` | Dimension | 793 | `CUSTOMER_KEY` | `CUSTOMER_ID` | Customer name and market segment (`Consumer`, `Corporate`, `Home Office`) |
| `DIM_PRODUCT` | Dimension | 1,894 | `PRODUCT_KEY` | `(PRODUCT_ID, CATEGORY, SUB_CATEGORY, PRODUCT_NAME)` | Product hierarchy; surrogate key resolves 32 `PRODUCT_ID`s that share multiple product names |
| `DIM_GEOGRAPHY` | Dimension | 632 | `GEOGRAPHY_KEY` | `(COUNTRY, REGION, STATE, CITY, POSTAL_CODE)` | Geographic hierarchy with zero-padded 5-digit `POSTAL_CODE` (`VARCHAR2(10 CHAR)`) |
| `DIM_DATE` | Dimension | 1,826 | `DATE_KEY` | `FULL_DATE` | Continuous calendar (`2014-01-01` to `2018-12-31`), supporting role-playing joins on `ORDER_DATE_KEY` and `SHIP_DATE_KEY` |

## 3. Foreign Key & Index Design

- **Foreign Keys on `FACT_SALES`:**
  - `FK_FACT_ORDER_DATE` → `DIM_DATE(DATE_KEY)`
  - `FK_FACT_SHIP_DATE` → `DIM_DATE(DATE_KEY)`
  - `FK_FACT_CUSTOMER` → `DIM_CUSTOMER(CUSTOMER_KEY)`
  - `FK_FACT_PRODUCT` → `DIM_PRODUCT(PRODUCT_KEY)`
  - `FK_FACT_GEOGRAPHY` → `DIM_GEOGRAPHY(GEOGRAPHY_KEY)`
- **B-Tree Indexes:** Created on all 5 FK columns, `ORDER_ID`, `SHIP_MODE`, and common dimension filter pairs (`(YEAR, MONTH_NUM)`, `(CATEGORY, SUB_CATEGORY)`, `(REGION, STATE)`, `SEGMENT`).

## 4. Power BI Reusable Views (`sql/views/01_dashboard_views.sql`)

| View Name | Grain | Purpose |
|---|---|---|
| `VW_SALES_KPI` | 1 summary row | Executive KPI banner (`TOTAL_SALES`, `TOTAL_PROFIT`, `TOTAL_ORDERS`, `AOV`, `PROFIT_MARGIN_PCT`) |
| `VW_MONTHLY_SALES` | Year-Month | Monthly trend, MoM % growth (`LAG`), and YTD cumulative sales (`SUM() OVER()`) |
| `VW_TOP_10_PRODUCTS` | Top 10 SKUs | Top 10 revenue-generating products with profit margin |
| `VW_REGIONAL_SALES` | Country-Region-State | Geographic performance and national sales share |
| `VW_CATEGORY_SALES` | Category-Sub-Category | Category profitability, discount rate, and sales share |
| `VW_CUSTOMER_PERFORMANCE` | Customer | Customer revenue ranking, order frequency, first/last order dates |
| `VW_SHIPPING_ANALYSIS` | Ship Mode-Year | Fulfillment lead-time SLA (`AVG_SHIPPING_DAYS`, <=2d vs >5d line counts) |

## 5. Reconciliation Note on Distinct Order Count

- Raw CSV (`9,994` rows) contains `5,009` distinct `Order ID`s.
- Removing exact duplicate `ROW_ID = 3407` (`Order ID = US-2014-150119`) leaves `3` other line items on that same order, so cleaned `FACT_SALES` (`9,993` rows) retains **`5,009` distinct orders** (with `Total Sales = 2,296,919.4883`, `Total Profit = 286,409.0805`, `Total Quantity = 37,871`).
