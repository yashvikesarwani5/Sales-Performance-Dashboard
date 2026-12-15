# Oracle Star Schema Architecture Documentation

## 1. Star Schema Overview (`retail_customer_sales_dataset.csv`)

The database schema uses a **Kimball Star Schema** built directly from the cleaned CSV exports in `data/processed/`:

| Table Name | Grain | Expected Rows | Primary Key | Foreign Keys / Role |
|---|---|---:|---|---|
| `FACT_SALES` | 1 row per unique transaction (`TXN...`) | `7,000` | `SALES_LINE_KEY` | `ORDER_DATE_KEY`, `DELIVERY_DATE_KEY`, `CUSTOMER_KEY`, `PRODUCT_KEY`, `GEOGRAPHY_KEY` |
| `DIM_CUSTOMER` | 1 row per unique `CUSTOMER_ID` | `1,576` | `CUSTOMER_KEY` | Demographics (`GENDER`, `AGE`, `INCOME`, `AGE_GROUP`, `INCOME_BRACKET`) |
| `DIM_PRODUCT` | 1 row per unique `(CATEGORY, PRODUCT)` | `25` | `PRODUCT_KEY` | Product catalog (`PRODUCT_CATEGORY`, `PRODUCT_NAME`) |
| `DIM_GEOGRAPHY` | 1 row per unique `(COUNTRY, REGION, STATE, CITY)` | `48` | `GEOGRAPHY_KEY` | Location hierarchy (`India` > `4` Regions > `16` States > `48` Cities) |
| `DIM_DATE` | 1 row per calendar day (`2023-01-01`..`2025-12-31`) | `1,096` | `DATE_KEY` | Role-playing calendar (`ORDER_DATE_KEY` active, `DELIVERY_DATE_KEY` inactive) |

## 2. Execution Disclosure

No live Oracle Database instance was configured in the local workspace; therefore, all Oracle SQL DDL, queries, views, and `01_validate_database.sql` underwent **static Oracle compatibility validation**, and `sql/loading/02_load_data.py --dry-run` verified CSV headers and type bindings. Live Oracle DB execution remains unexecuted until `ORACLE_USER`, `ORACLE_PASSWORD`, and `ORACLE_DSN` are configured.
