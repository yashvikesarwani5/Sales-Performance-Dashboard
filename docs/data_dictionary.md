# Star Schema Data Dictionary (`retail_customer_sales_dataset.csv`)

## 1. `fact_sales.csv` (7,000 rows, transaction grain)

| Column | Type | Description |
|---|---|---|
| `sales_line_key` | Integer (PK) | Surrogate primary key (1..7,000) |
| `transaction_id` | String (UK) | Unique cleaned retail transaction ID (`TXN...`) |
| `order_date_key` | Integer (FK) | `YYYYMMDD` foreign key to `DIM_DATE.date_key` (active relationship) |
| `delivery_date_key` | Integer (FK) | `YYYYMMDD` foreign key to `DIM_DATE.date_key` (inactive relationship) |
| `customer_key` | Integer (FK) | Foreign key to `DIM_CUSTOMER.customer_key` |
| `product_key` | Integer (FK) | Foreign key to `DIM_PRODUCT.product_key` |
| `geography_key` | Integer (FK) | Foreign key to `DIM_GEOGRAPHY.geography_key` |
| `customer_segment` | String | Order-level customer segment (`Consumer`, `Corporate`, `Home Office`) |
| `payment_method` | String | Payment channel (`Net Banking`, `Debit Card`, `UPI`, `Cash on Delivery`, `Credit Card`) |
| `delivery_mode` | String | Fulfillment tier (`Standard`, `Express`, `Same-Day`) |
| `delivery_days` | Integer | Days elapsed between `order_date` and `delivery_date` (`>= 0`) |
| `quantity` | Integer | Units purchased (`1..10`) |
| `unit_price` | Decimal(12,2) | Gross unit price before discount |
| `discount` | Decimal(6,4) | Fractional discount rate in `[0.00, 0.50]` |
| `discount_band` | String | Analytical discount bucket (`1. Low (0-10%)` .. `5. Deep (>40%)`) |
| `gross_sales` | Decimal(14,2) | `quantity * unit_price` |
| `discount_amount` | Decimal(14,2) | `gross_sales - sales` |
| `sales` | Decimal(14,2) | Net sales revenue after discount |
| `cost` | Decimal(14,2) | Total transaction cost |
| `profit` | Decimal(14,2) | Net profit (`sales - cost`) |
| `profit_margin` | Decimal(10,6) | Transaction profit margin ratio (`profit / sales`) |
| `customer_rating` | Decimal(3,1) | Customer rating (`1.0..5.0`) |
| `satisfaction_level` | String | Customer satisfaction band (`High`, `Medium`, `Low`) |
| `returned` | String | Return indicator (`Yes` / `No`) |
| `return_flag` | Integer | Binary return indicator (`1` = Returned, `0` = Retained) |

## 2. Dimension Tables

- **`dim_customer.csv` (1,576 rows):** `customer_key` (PK), `customer_id` (UK), `gender`, `age`, `income`, `age_group`, `income_bracket`
- **`dim_product.csv` (25 rows):** `product_key` (PK), `product_category`, `product_name`
- **`dim_geography.csv` (48 rows):** `geography_key` (PK), `country`, `region`, `state`, `city`
- **`dim_date.csv` (1,096 rows, 2023-01-01 to 2025-12-31):** `date_key` (PK), `full_date`, `year`, `quarter`, `quarter_name`, `month_num`, `month_name`, `month_short`, `year_month`, `day_of_month`, `day_of_week`, `day_name`, `is_weekend`
