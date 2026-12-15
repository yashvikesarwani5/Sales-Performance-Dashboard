# Power BI Star Schema Data Model

## 1. Model Overview

The semantic model in [Sales_Performance_Dashboard.SemanticModel](file:///c:/Users/yashv/OneDrive/Desktop/Sales-Performance-Dashboard/powerbi/Sales_Performance_Dashboard.SemanticModel) implements a **single-direction Star Schema** matching the Phase 2 CSVs and Phase 3 Oracle DDL identically:

```text
                   +------------------+
                   |   DIM_CUSTOMER   |
                   | PK: customer_key |
                   +--------+---------+
                            | 1:N (Active)
+------------------+        |        +-------------------+
|   DIM_PRODUCT    | 1:N    v   1:N  |   DIM_GEOGRAPHY   |
| PK: product_key  +---> FACT_SALES <--+ PK: geography_key |
+------------------+        ^        +-------------------+
  (Active)                  | N:1
                   +--------+---------+
                   |     DIM_DATE     |
                   |   PK: date_key   |
                   +------------------+
                   - Active:   FACT_SALES[order_date_key] -> DIM_DATE[date_key]
                   - Inactive: FACT_SALES[ship_date_key]  -> DIM_DATE[date_key]
```

## 2. Relationships Configured (`relationships.tmdl`)

| From Table & Column | To Table & Column | Cardinality | Cross-Filter | Status | Purpose |
|---|---|---|---|---|---|
| `FACT_SALES[customer_key]` | `DIM_CUSTOMER[customer_key]` | Many-to-One (`*:1`) | Single | Active | Customer & segment slicing |
| `FACT_SALES[product_key]` | `DIM_PRODUCT[product_key]` | Many-to-One (`*:1`) | Single | Active | Resolves 32 `product_id`s with multiple names cleanly |
| `FACT_SALES[geography_key]` | `DIM_GEOGRAPHY[geography_key]` | Many-to-One (`*:1`) | Single | Active | Region/State/City/ZIP slicing & map visuals |
| `FACT_SALES[order_date_key]` | `DIM_DATE[date_key]` | Many-to-One (`*:1`) | Single | Active | Primary calendar & Time Intelligence (`MoM`, `YoY`) |
| `FACT_SALES[ship_date_key]` | `DIM_DATE[date_key]` | Many-to-One (`*:1`) | Single | **Inactive** | Activated on demand via `USERELATIONSHIP` (`[Sales by Ship Date]`) |

## 3. Model Best Practices Applied

- **No Many-to-Many Joins:** Surrogate key `product_key` (1,894 unique SKUs) avoids duplicating sales when `product_id` has multiple names.
- **Hidden Technical Keys & Base Columns:** Foreign keys and raw additive columns on `FACT_SALES` are hidden so report authors use `_Measures` explicitly.
- **Proper Calendar Sorting:** `DIM_DATE[month_name]` and `month_short` sort by `month_num` (`Jan`..`Dec`); `day_name` sorts by `day_of_week` (`Mon`..`Sun`).
- **Drill-Down Hierarchies:**
  - `DIM_PRODUCT`: `Category` → `Sub-Category` → `Product`
  - `DIM_CUSTOMER`: `Segment` → `Customer`
  - `DIM_GEOGRAPHY`: `Region` → `State` → `City` → `Postal Code`
  - `DIM_DATE`: `Year` → `Quarter` → `Month` → `Date`

## 4. Seamless Switch from CSV to Oracle Database

Because all table names, column names, surrogate keys, and relationships are identical between `data/processed/*.csv` and the Phase 3 Oracle tables (`FACT_SALES`, `DIM_CUSTOMER`, `DIM_PRODUCT`, `DIM_GEOGRAPHY`, `DIM_DATE`), switching to Oracle requires **zero changes** to DAX measures, relationships, or report visuals:

1. Open **Transform Data (Power Query Editor)** in Power BI Desktop.
2. For each of the 5 tables (`FACT_SALES`, `DIM_CUSTOMER`, `DIM_PRODUCT`, `DIM_GEOGRAPHY`, `DIM_DATE`), replace the `Source` step in Advanced Editor:
   ```powerquery
   let
       Source = Oracle.Database("localhost:1521/FREEPDB1", [HierarchicalNavigation=true]),
       Schema = Source{[Schema="SALES_ANALYTICS"]}[Data],
       TableData = Schema{[Name="FACT_SALES"]}[Data],
       LowerCols = Table.TransformColumnNames(TableData, Text.Lower)
   in
       LowerCols
   ```
3. Click **Close & Apply**. All 22 DAX measures and 4 report pages remain intact.
