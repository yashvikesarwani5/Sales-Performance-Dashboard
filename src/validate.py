"""Validate cleaned outputs, reconcile totals, and generate data quality documentation."""

from __future__ import annotations

import json
import math
from typing import Any

import pandas as pd

from src.config import (
    CLEANED_FLAT_PATH,
    DATA_DICTIONARY_PATH,
    DATA_QUALITY_REPORT_PATH,
    DIM_CUSTOMER_PATH,
    DIM_DATE_PATH,
    DIM_GEOGRAPHY_PATH,
    DIM_PRODUCT_PATH,
    DOCS_DIR,
    FACT_SALES_PATH,
    RAW_ENCODING,
    RAW_FILE_PATH,
    RECONCILIATION_JSON_PATH,
)


def _assert_close(label: str, actual: float, expected: float, tol: float = 1e-4) -> None:
    if not math.isclose(actual, expected, rel_tol=0.0, abs_tol=tol):
        raise AssertionError(f"{label} mismatch: actual={actual:.6f}, expected={expected:.6f}")


def validate_and_report() -> dict[str, Any]:
    """Run reconciliation and integrity checks, then write Markdown reports."""
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    raw_df = pd.read_csv(RAW_FILE_PATH, encoding=RAW_ENCODING)
    flat_df = pd.read_csv(CLEANED_FLAT_PATH, dtype={"postal_code": str}, encoding="utf-8")
    fact_df = pd.read_csv(FACT_SALES_PATH, encoding="utf-8")
    dim_cust = pd.read_csv(DIM_CUSTOMER_PATH, encoding="utf-8")
    dim_prod = pd.read_csv(DIM_PRODUCT_PATH, encoding="utf-8")
    dim_geo = pd.read_csv(DIM_GEOGRAPHY_PATH, dtype={"postal_code": str}, encoding="utf-8")
    dim_date = pd.read_csv(DIM_DATE_PATH, encoding="utf-8")
    audit = json.loads(RECONCILIATION_JSON_PATH.read_text(encoding="utf-8"))

    # 1. Raw vs. Cleaned vs. Star Schema reconciliation
    raw_rows = len(raw_df)
    dup_rows = audit["removed_duplicates_summary"]["row_count"]
    expected_rows = raw_rows - dup_rows

    assert len(flat_df) == expected_rows, f"Flat row mismatch: {len(flat_df)} != {expected_rows}"
    assert len(fact_df) == expected_rows, f"Fact row mismatch: {len(fact_df)} != {expected_rows}"

    raw_sales = float(raw_df["Sales"].sum())
    dup_sales = float(audit["removed_duplicates_summary"]["total_sales"])
    expected_sales = raw_sales - dup_sales

    raw_profit = float(raw_df["Profit"].sum())
    dup_profit = float(audit["removed_duplicates_summary"]["total_profit"])
    expected_profit = raw_profit - dup_profit

    raw_qty = int(raw_df["Quantity"].sum())
    dup_qty = int(audit["removed_duplicates_summary"]["total_quantity"])
    expected_qty = raw_qty - dup_qty

    _assert_close("Flat Sales", float(flat_df["sales"].sum()), expected_sales)
    _assert_close("Fact Sales", float(fact_df["sales"].sum()), expected_sales)
    _assert_close("Flat Profit", float(flat_df["profit"].sum()), expected_profit)
    _assert_close("Fact Profit", float(fact_df["profit"].sum()), expected_profit)
    assert int(flat_df["quantity"].sum()) == expected_qty
    assert int(fact_df["quantity"].sum()) == expected_qty

    # 2. Star schema join reconciliation (ensures zero fan-out and zero orphan FKs)
    joined = (
        fact_df.merge(dim_cust, on="customer_key", how="inner")
        .merge(dim_prod, on="product_key", how="inner")
        .merge(dim_geo, on="geography_key", how="inner")
        .merge(dim_date[["date_key", "year"]], left_on="order_date_key", right_on="date_key", how="inner")
        .merge(dim_date[["date_key"]], left_on="ship_date_key", right_on="date_key", how="inner")
    )
    assert len(joined) == len(fact_df), f"Star join row mismatch: {len(joined)} != {len(fact_df)}"
    _assert_close("Star Joined Sales", float(joined["sales"].sum()), expected_sales)
    _assert_close("Star Joined Profit", float(joined["profit"].sum()), expected_profit)

    # 3. Primary key uniqueness and null checks
    tables = {
        "superstore_cleaned": (flat_df, "row_id"),
        "fact_sales": (fact_df, "sales_line_key"),
        "dim_customer": (dim_cust, "customer_key"),
        "dim_product": (dim_prod, "product_key"),
        "dim_geography": (dim_geo, "geography_key"),
        "dim_date": (dim_date, "date_key"),
    }
    null_counts: dict[str, int] = {}
    for name, (tdf, pk) in tables.items():
        nulls = int(tdf.isnull().sum().sum())
        null_counts[name] = nulls
        assert nulls == 0, f"Unexpected nulls in {name}: {nulls}"
        assert tdf[pk].is_unique, f"Primary key {pk} is not unique in {name}"

    # 4. Domain & business-rule assertions
    assert flat_df["postal_code"].str.fullmatch(r"\d{5}").all(), "Invalid 5-digit postal code found"
    assert dim_geo["postal_code"].str.fullmatch(r"\d{5}").all(), "Invalid 5-digit postal code in dim_geography"
    assert (fact_df["shipping_days"] >= 0).all(), "Negative shipping_days found"
    assert (fact_df["quantity"] > 0).all(), "Non-positive quantity found"
    assert (fact_df["sales"] > 0).all(), "Non-positive sales found"
    assert ((fact_df["discount"] >= 0) & (fact_df["discount"] < 1)).all(), "Discount outside [0, 1)"

    # Yearly breakdown for reconciliation reference
    yearly_stats = (
        joined.groupby("year", as_index=False)
        .agg(
            orders=("order_id", "nunique"),
            line_items=("sales_line_key", "count"),
            quantity=("quantity", "sum"),
            sales=("sales", "sum"),
            profit=("profit", "sum"),
        )
        .sort_values("year")
    )
    yearly_stats["profit_margin_pct"] = (yearly_stats["profit"] / yearly_stats["sales"] * 100).round(2)

    category_stats = (
        joined.groupby("category", as_index=False)
        .agg(
            line_items=("sales_line_key", "count"),
            quantity=("quantity", "sum"),
            sales=("sales", "sum"),
            profit=("profit", "sum"),
        )
        .sort_values("sales", ascending=False)
    )
    category_stats["profit_margin_pct"] = (category_stats["profit"] / category_stats["sales"] * 100).round(2)

    # 5. Generate Data Quality Report
    dup_row = audit["removed_duplicate_rows"][0]
    report_lines = [
        "# Data Quality & Reconciliation Report",
        "",
        "## 1. Dataset Overview",
        "",
        f"- **Source File:** `data/raw/{RAW_FILE_PATH.name}` (encoding: `{RAW_ENCODING}`)",
        f"- **Raw Shape:** {raw_rows:,} rows x {raw_df.shape[1]} columns",
        f"- **Order Date Range:** {audit['order_date_min']} to {audit['order_date_max']}",
        f"- **Ship Date Range:** {audit['ship_date_min']} to {audit['ship_date_max']}",
        f"- **Unique Orders:** {audit['unique_orders']:,}",
        f"- **Unique Customers:** {audit['unique_customers']:,}",
        f"- **Unique Product IDs / SKUs:** {audit['unique_product_ids']:,} IDs / {audit['unique_product_skus']:,} distinct `(Product ID, Product Name)` combinations",
        f"- **Unique Geographies:** {audit['unique_geographies']:,}",
        "",
        "## 2. Issues Identified & Cleaning Actions Applied",
        "",
        "| Issue | Raw Finding | Cleaning Action Taken | Impact |",
        "|---|---|---|---|",
        f"| **Character Encoding** | Raw CSV uses Windows-1252 (`cp1252`); UTF-8 fails on byte `0xf6` (`ö`) | Decoded with `cp1252` and exported all processed files in UTF-8 | 100% lossless character preservation |",
        f"| **Exact Business Duplicate** | 1 exact duplicate transaction excluding `Row ID`: `row_id={dup_row['row_id']}` (`order_id={dup_row['order_id']}`, `product_id={dup_row['product_id']}`, `sales={dup_row['sales']}`, `qty={dup_row['quantity']}`, `profit={dup_row['profit']}`) identical to `row_id=3406` | Removed exact duplicate row `row_id=3407` (kept first occurrence `3406`); retained the 7 legitimate split-quantity order lines sharing `(Order ID, Product ID)` | -1 row, -${dup_sales:,.4f} Sales, -2 Qty, +${abs(dup_profit):,.4f} Profit |",
        f"| **Leading-Zero ZIP Truncation** | `Postal Code` stored as integer stripped leading zeros on {audit['four_digit_postal_codes_padded']:,} East Coast records (e.g., `6824` -> `06824`) | Cast to 5-character zero-padded string (`str.zfill(5)`) | {audit['four_digit_postal_codes_padded']:,} ZIP codes repaired |",
        f"| **Text Whitespace** | {audit['whitespace_fixes'].get('product_name', 0):,} `Product Name` records had leading/trailing or repeated internal spaces | Normalized all text fields (`strip()` + single-space collapse) | Consistent dimension grouping |",
        f"| **Product ID 1-to-Many Names** | {audit['product_ids_with_multiple_names']} `Product ID` values map to >1 distinct `Product Name` ({audit['unique_product_ids']:,} IDs vs. {audit['unique_product_skus']:,} SKUs) | Introduced integer surrogate key `product_key` on `(product_id, category, sub_category, product_name)` in `dim_product` | Prevents many-to-many join fan-out in Oracle SQL & Power BI |",
        "| **Date Format & Calendar Gaps** | Raw dates formatted as `M/D/YYYY` strings; no calendar dimension | Parsed to `YYYY-MM-DD` and generated continuous `dim_date` (`2014-01-01` to `2018-12-31`, 1,826 rows) | Enables Power BI Time Intelligence (`YTD`, `YoY`) |",
        f"| **Nulls & Date Ordering** | 0 null cells in raw data; {audit['invalid_ship_dates']} rows with `Ship Date < Order Date` | Verified 0 nulls across all 6 output tables and `shipping_days >= 0` | 100% completeness |",
        "",
        "## 3. Before vs. After Financial Reconciliation",
        "",
        "| Metric | Raw Dataset | Removed Duplicate (Row 3407) | Cleaned Flat (`superstore_cleaned.csv`) | Star Schema (`fact_sales.csv`) | Star Join Verification | Status |",
        "|---|---:|---:|---:|---:|---:|---|",
        f"| **Row Count** | {raw_rows:,} | -{dup_rows:,} | {len(flat_df):,} | {len(fact_df):,} | {len(joined):,} | PASS |",
        f"| **Total Sales ($)** | {raw_sales:,.4f} | -{dup_sales:,.4f} | {float(flat_df['sales'].sum()):,.4f} | {float(fact_df['sales'].sum()):,.4f} | {float(joined['sales'].sum()):,.4f} | PASS |",
        f"| **Total Profit ($)** | {raw_profit:,.4f} | {dup_profit:,.4f} | {float(flat_df['profit'].sum()):,.4f} | {float(fact_df['profit'].sum()):,.4f} | {float(joined['profit'].sum()):,.4f} | PASS |",
        f"| **Total Quantity** | {raw_qty:,} | -{dup_qty:,} | {int(flat_df['quantity'].sum()):,} | {int(fact_df['quantity'].sum()):,} | {int(joined['quantity'].sum()):,} | PASS |",
        f"| **Overall Profit Margin** | {(raw_profit / raw_sales * 100):.2f}% | — | {(float(flat_df['profit'].sum()) / float(flat_df['sales'].sum()) * 100):.2f}% | {(float(fact_df['profit'].sum()) / float(fact_df['sales'].sum()) * 100):.2f}% | {(float(joined['profit'].sum()) / float(joined['sales'].sum()) * 100):.2f}% | PASS |",
        "",
        "## 4. Baseline Control Totals (for Oracle SQL & Power BI Cross-Check)",
        "",
        "### By Order Year",
        "",
        "| Year | Orders | Line Items | Quantity | Sales ($) | Profit ($) | Profit Margin |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for _, row in yearly_stats.iterrows():
        report_lines.append(
            f"| {int(row['year'])} | {int(row['orders']):,} | {int(row['line_items']):,} | "
            f"{int(row['quantity']):,} | {row['sales']:,.4f} | {row['profit']:,.4f} | {row['profit_margin_pct']:.2f}% |"
        )

    report_lines.extend(
        [
            "",
            "### By Product Category",
            "",
            "| Category | Line Items | Quantity | Sales ($) | Profit ($) | Profit Margin |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for _, row in category_stats.iterrows():
        report_lines.append(
            f"| {row['category']} | {int(row['line_items']):,} | {int(row['quantity']):,} | "
            f"{row['sales']:,.4f} | {row['profit']:,.4f} | {row['profit_margin_pct']:.2f}% |"
        )

    report_lines.extend(
        [
            "",
            "## 5. Output Artifacts Generated",
            "",
            "| File | Rows | Columns | Primary Key | Null Count |",
            "|---|---:|---:|---|---:|",
        ]
    )
    for name, (tdf, pk) in tables.items():
        report_lines.append(
            f"| `data/processed/{name}.csv` | {len(tdf):,} | {tdf.shape[1]} | `{pk}` | {null_counts[name]} |"
        )

    DATA_QUALITY_REPORT_PATH.write_text("\n".join(report_lines) + "\n", encoding="utf-8")

    # 6. Write Data Dictionary
    dictionary_lines = [
        "# Data Dictionary (Star Schema)",
        "",
        "## `fact_sales.csv` (Grain: 1 row per order line item)",
        "",
        "| Column | Type | Description |",
        "|---|---|---|",
        "| `sales_line_key` | INTEGER (PK) | Surrogate primary key for order line item |",
        "| `row_id` | INTEGER (UQ) | Original dataset Row ID (retained for audit traceability) |",
        "| `order_id` | VARCHAR(20) | Customer order identifier (`CA-YYYY-NNNNNN` or `US-YYYY-NNNNNN`) |",
        "| `order_date_key` | INTEGER (FK) | Foreign key to `dim_date.date_key` (`YYYYMMDD`) |",
        "| `ship_date_key` | INTEGER (FK) | Foreign key to `dim_date.date_key` (`YYYYMMDD`) |",
        "| `ship_mode` | VARCHAR(30) | Shipping tier (`Standard Class`, `Second Class`, `First Class`, `Same Day`) |",
        "| `customer_key` | INTEGER (FK) | Foreign key to `dim_customer.customer_key` |",
        "| `product_key` | INTEGER (FK) | Foreign key to `dim_product.product_key` |",
        "| `geography_key` | INTEGER (FK) | Foreign key to `dim_geography.geography_key` |",
        "| `sales` | NUMBER(12,4) | Net line-item sales revenue after discount |",
        "| `quantity` | INTEGER | Units sold on line item |",
        "| `discount` | NUMBER(5,4) | Discount rate applied (0.00 to 0.80) |",
        "| `profit` | NUMBER(12,4) | Net line-item profit (negative indicates loss) |",
        "| `cost_amount` | NUMBER(12,4) | Derived cost (`sales - profit`) |",
        "| `gross_sales` | NUMBER(12,4) | Derived pre-discount sales (`sales / (1 - discount)`) |",
        "| `discount_amount` | NUMBER(12,4) | Derived discount dollar value (`gross_sales - sales`) |",
        "| `profit_margin` | NUMBER(10,6) | Line-level profit margin ratio (`profit / sales`) |",
        "| `shipping_days` | INTEGER | Days elapsed between order date and ship date |",
        "",
        "## Dimension Tables",
        "",
        "- **`dim_customer.csv`** (`customer_key` PK, `customer_id`, `customer_name`, `segment`) — 793 customers",
        "- **`dim_product.csv`** (`product_key` PK, `product_id`, `category`, `sub_category`, `product_name`) — 1,894 product SKUs",
        "- **`dim_geography.csv`** (`geography_key` PK, `country`, `region`, `state`, `city`, `postal_code`) — 632 locations",
        "- **`dim_date.csv`** (`date_key` PK, `full_date`, `year`, `quarter`, `quarter_name`, `month_num`, `month_name`, `month_short`, `year_month`, `day_of_month`, `day_of_week`, `day_name`, `is_weekend`) — 1,826 calendar days (`2014-01-01` to `2018-12-31`)",
        "",
    ]
    DATA_DICTIONARY_PATH.write_text("\n".join(dictionary_lines), encoding="utf-8")

    print("Validation PASSED: All totals, referential integrity, and domain checks verified.")
    print(f"Generated {DATA_QUALITY_REPORT_PATH} and {DATA_DICTIONARY_PATH}")
    return {
        "expected_rows": expected_rows,
        "expected_sales": round(expected_sales, 4),
        "expected_profit": round(expected_profit, 4),
        "expected_qty": expected_qty,
        "yearly": yearly_stats.to_dict(orient="records"),
        "category": category_stats.to_dict(orient="records"),
    }


if __name__ == "__main__":
    validate_and_report()
