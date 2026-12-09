# Data Dictionary (Star Schema)

## `fact_sales.csv` (Grain: 1 row per order line item)

| Column | Type | Description |
|---|---|---|
| `sales_line_key` | INTEGER (PK) | Surrogate primary key for order line item |
| `row_id` | INTEGER (UQ) | Original dataset Row ID (retained for audit traceability) |
| `order_id` | VARCHAR(20) | Customer order identifier (`CA-YYYY-NNNNNN` or `US-YYYY-NNNNNN`) |
| `order_date_key` | INTEGER (FK) | Foreign key to `dim_date.date_key` (`YYYYMMDD`) |
| `ship_date_key` | INTEGER (FK) | Foreign key to `dim_date.date_key` (`YYYYMMDD`) |
| `ship_mode` | VARCHAR(30) | Shipping tier (`Standard Class`, `Second Class`, `First Class`, `Same Day`) |
| `customer_key` | INTEGER (FK) | Foreign key to `dim_customer.customer_key` |
| `product_key` | INTEGER (FK) | Foreign key to `dim_product.product_key` |
| `geography_key` | INTEGER (FK) | Foreign key to `dim_geography.geography_key` |
| `sales` | NUMBER(12,4) | Net line-item sales revenue after discount |
| `quantity` | INTEGER | Units sold on line item |
| `discount` | NUMBER(5,4) | Discount rate applied (0.00 to 0.80) |
| `profit` | NUMBER(12,4) | Net line-item profit (negative indicates loss) |
| `cost_amount` | NUMBER(12,4) | Derived cost (`sales - profit`) |
| `gross_sales` | NUMBER(12,4) | Derived pre-discount sales (`sales / (1 - discount)`) |
| `discount_amount` | NUMBER(12,4) | Derived discount dollar value (`gross_sales - sales`) |
| `profit_margin` | NUMBER(10,6) | Line-level profit margin ratio (`profit / sales`) |
| `shipping_days` | INTEGER | Days elapsed between order date and ship date |

## Dimension Tables

- **`dim_customer.csv`** (`customer_key` PK, `customer_id`, `customer_name`, `segment`) — 793 customers
- **`dim_product.csv`** (`product_key` PK, `product_id`, `category`, `sub_category`, `product_name`) — 1,894 product SKUs
- **`dim_geography.csv`** (`geography_key` PK, `country`, `region`, `state`, `city`, `postal_code`) — 632 locations
- **`dim_date.csv`** (`date_key` PK, `full_date`, `year`, `quarter`, `quarter_name`, `month_num`, `month_name`, `month_short`, `year_month`, `day_of_month`, `day_of_week`, `day_name`, `is_weekend`) — 1,826 calendar days (`2014-01-01` to `2018-12-31`)
