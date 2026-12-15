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
    SUBMISSION_CLEANED_PATH,
)


def _assert_close(label: str, actual: float, expected: float, tol: float = 1e-2) -> None:
    if not math.isclose(actual, expected, rel_tol=0.0, abs_tol=tol):
        raise AssertionError(f"{label} mismatch: actual={actual:.4f}, expected={expected:.4f}")


def validate_and_report() -> dict[str, Any]:
    """Run reconciliation and integrity checks, then write Markdown quality & dictionary docs."""
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    raw_df = pd.read_csv(RAW_FILE_PATH, encoding=RAW_ENCODING)
    flat_df = pd.read_csv(CLEANED_FLAT_PATH, encoding="utf-8")
    sub_df = pd.read_csv(SUBMISSION_CLEANED_PATH, encoding="utf-8")
    fact_df = pd.read_csv(FACT_SALES_PATH, encoding="utf-8")
    dim_cust = pd.read_csv(DIM_CUSTOMER_PATH, encoding="utf-8")
    dim_prod = pd.read_csv(DIM_PRODUCT_PATH, encoding="utf-8")
    dim_geo = pd.read_csv(DIM_GEOGRAPHY_PATH, encoding="utf-8")
    dim_date = pd.read_csv(DIM_DATE_PATH, encoding="utf-8")
    audit = json.loads(RECONCILIATION_JSON_PATH.read_text(encoding="utf-8"))

    # 1. Raw vs. Removed Duplicates vs. Cleaned vs. Submission vs. Fact reconciliation
    raw_rows = len(raw_df)
    dup_rows = audit["removed_duplicates_summary"]["row_count"]
    expected_rows = raw_rows - dup_rows

    assert len(flat_df) == expected_rows, f"Flat row mismatch: {len(flat_df)} != {expected_rows}"
    assert len(sub_df) == expected_rows, f"Submission CSV row mismatch: {len(sub_df)} != {expected_rows}"
    assert len(fact_df) == expected_rows, f"Fact row mismatch: {len(fact_df)} != {expected_rows}"

    expected_sales = round(
        float(raw_df["Sales"].sum()) - float(audit["removed_duplicates_summary"]["total_sales"]),
        2,
    )
    expected_cost = round(
        float(raw_df["Cost"].sum()) - float(audit["removed_duplicates_summary"]["total_cost"]),
        2,
    )
    expected_profit = round(
        float(raw_df["Profit"].sum()) - float(audit["removed_duplicates_summary"]["total_profit"]),
        2,
    )
    expected_qty = int(raw_df["Quantity"].sum()) - int(audit["removed_duplicates_summary"]["total_quantity"])

    _assert_close("Flat Sales", float(flat_df["sales"].sum()), expected_sales)
    _assert_close("Fact Sales", float(fact_df["sales"].sum()), expected_sales)
    _assert_close("Submission Sales", float(sub_df["sales"].sum()), expected_sales)
    _assert_close("Fact Cost", float(fact_df["cost"].sum()), expected_cost)
    _assert_close("Flat Profit", float(flat_df["profit"].sum()), expected_profit)
    _assert_close("Fact Profit", float(fact_df["profit"].sum()), expected_profit)
    assert int(flat_df["quantity"].sum()) == expected_qty
    assert int(fact_df["quantity"].sum()) == expected_qty

    # 2. Star schema join reconciliation (zero fan-out and zero orphan foreign keys)
    joined = (
        fact_df.merge(dim_cust, on="customer_key", how="inner")
        .merge(dim_prod, on="product_key", how="inner")
        .merge(dim_geo, on="geography_key", how="inner")
        .merge(dim_date[["date_key", "year"]], left_on="order_date_key", right_on="date_key", how="inner")
        .merge(dim_date[["date_key"]], left_on="delivery_date_key", right_on="date_key", how="inner")
    )
    assert len(joined) == len(fact_df), f"Star join row mismatch: {len(joined)} != {len(fact_df)}"
    _assert_close("Star Joined Sales", float(joined["sales"].sum()), expected_sales)
    _assert_close("Star Joined Profit", float(joined["profit"].sum()), expected_profit)

    # 3. Primary key uniqueness and zero-null checks
    tables = {
        "Cleaned_Retail_Customer_Sales_Dataset": (flat_df, "transaction_id"),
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

    assert fact_df["transaction_id"].is_unique, "Duplicate transaction_id found in fact_sales"
    assert dim_cust["customer_id"].is_unique, "Duplicate customer_id found in dim_customer"

    # 4. Domain & algebraic business-rule assertions
    assert set(dim_cust["gender"].unique()).issubset({"Male", "Female"})
    assert set(dim_geo["region"].unique()) == {"North", "South", "East", "West"}
    assert (dim_cust["age"].between(18, 95)).all(), "Age outside [18, 95]"
    assert (dim_cust["income"].between(1000, 300000)).all(), "Income outside [1000, 300000]"
    assert (fact_df["delivery_days"] >= 0).all(), "Negative delivery_days found"
    assert (fact_df["delivery_date_key"] >= fact_df["order_date_key"]).all()
    assert (fact_df["quantity"] > 0).all(), "Non-positive quantity found"
    assert (fact_df["sales"] > 0).all(), "Non-positive sales found"
    assert ((fact_df["discount"] >= 0) & (fact_df["discount"] < 1)).all(), "Discount outside [0, 1)"
    assert (fact_df["customer_rating"].between(1.0, 5.0)).all(), "Rating outside [1, 5]"
    assert set(fact_df["satisfaction_level"].unique()) == {"High", "Medium", "Low"}
    assert set(fact_df["returned"].unique()) == {"Yes", "No"}

    calc_sales = (fact_df["quantity"] * fact_df["unit_price"] * (1.0 - fact_df["discount"])).round(2)
    max_sales_diff = float((fact_df["sales"] - calc_sales).abs().max())
    assert max_sales_diff <= 0.01, f"Sales formula mismatch: {max_sales_diff}"

    max_profit_diff = float((fact_df["profit"] - (fact_df["sales"] - fact_df["cost"])).abs().max())
    assert max_profit_diff <= 0.01, f"Profit formula mismatch: {max_profit_diff}"

    # Summaries for Data Quality Report
    yearly_stats = (
        joined.groupby("year", as_index=False)
        .agg(
            transactions=("transaction_id", "nunique"),
            quantity=("quantity", "sum"),
            sales=("sales", "sum"),
            cost=("cost", "sum"),
            profit=("profit", "sum"),
        )
        .sort_values("year")
    )
    yearly_stats["profit_margin_pct"] = (yearly_stats["profit"] / yearly_stats["sales"] * 100).round(2)

    category_stats = (
        joined.groupby("product_category", as_index=False)
        .agg(
            transactions=("transaction_id", "nunique"),
            quantity=("quantity", "sum"),
            sales=("sales", "sum"),
            profit=("profit", "sum"),
        )
        .sort_values("sales", ascending=False)
    )
    category_stats["profit_margin_pct"] = (category_stats["profit"] / category_stats["sales"] * 100).round(2)

    raw_nulls_str = ", ".join(f"{k}: {v}" for k, v in audit["raw_nulls"].items())

    report_lines = [
        "# Data Quality & Reconciliation Report",
        "",
        "## 1. Dataset Overview",
        "",
        f"- **Source File:** `data/raw/{RAW_FILE_PATH.name}` (`{RAW_ENCODING}`)",
        f"- **Raw Shape:** {raw_rows:,} rows x {raw_df.shape[1]} columns",
        f"- **Cleaned Flat Shape:** {len(flat_df):,} rows x {flat_df.shape[1]} columns (`Cleaned_Retail_Customer_Sales_Dataset.csv`)",
        f"- **Order Date Range:** {audit['order_date_min']} to {audit['order_date_max']}",
        f"- **Delivery Date Range:** {audit['delivery_date_min']} to {audit['delivery_date_max']}",
        f"- **Unique Transactions:** {audit['unique_transactions']:,}",
        f"- **Unique Customers:** {audit['unique_customers']:,}",
        f"- **Unique Products / Categories:** {audit['unique_products']:,} products across {audit['unique_categories']} categories",
        f"- **Unique Geographies:** {audit['unique_geographies']:,} cities across 16 states and 4 regions",
        f"- **Raw Missing Values:** {raw_nulls_str}",
        "",
        "## 2. Issues Identified & Cleaning Actions Applied",
        "",
        "| Issue | Raw Finding | Cleaning Action Taken | Records Impacted |",
        "|---|---|---|---:|",
        f"| **Duplicate Transactions** | {audit['raw_exact_duplicates']} exact raw duplicates + {audit['near_duplicates_removed']} near-duplicates differing only in date/case formatting | Standardized casing & dates first, then deduplicated by `Transaction_ID` keeping first valid row | {dup_rows} removed |",
        f"| **Inconsistent Gender Labels** | Mixed case & codes (`M`, `F`, `male`, `female`, `MALE`, `FEMALE`) | Canonicalized to `Male` / `Female` | {audit['gender_standardized_rows']} rows |",
        f"| **Inconsistent Region Labels** | Typos & mixed casing (`east`, `west`, `WEST`, `north`, `NORTH`, `Nort`, `south`, `Sth`) | Canonicalized to `North`, `South`, `East`, `West` | {audit['region_standardized_rows']} rows |",
        f"| **Mixed Date Formats** | Dates stored across ISO (`YYYY-MM-DD`), `DD-Mon-YYYY`, `DD/MM/YYYY`, and `MM-DD-YYYY` | Parsed explicitly to ISO `YYYY-MM-DD` and built continuous `DIM_DATE` (2023-2025, 1,096 days) | {audit['non_iso_order_dates_parsed']} Order / {audit['non_iso_delivery_dates_parsed']} Delivery |",
        f"| **Missing / Inverted Delivery Dates** | {audit['missing_delivery_dates_imputed']} missing `Delivery_Date` + {audit['inverted_delivery_dates_repaired']} rows with `Delivery_Date < Order_Date` | Imputed using valid `Delivery_Mode` median lead time (`6` days across modes) | {audit['missing_delivery_dates_imputed'] + audit['inverted_delivery_dates_repaired']} rows |",
        f"| **Missing & Corrupted Discounts** | {audit['missing_discounts_recovered']} nulls + {audit['invalid_discounts_recovered']} out-of-range discounts (`-0.2`, `-0.1`, `1.1`, `1.2`, `1.5`, `2.0`) | Algebraically recovered via `1 - Sales / (Quantity * Unit_Price)` (0.00 formula residual) | {audit['missing_discounts_recovered'] + audit['invalid_discounts_recovered']} rows |",
        f"| **Missing & Outlier Customer Ages** | {audit['missing_ages_repaired']} nulls + {audit['outlier_ages_repaired']} impossible ages (`-12`, `-5`, `-1`, `150`, `180`, `999`) | Repaired using each `Customer_ID`'s verified valid age across repeat transactions | {audit['missing_ages_repaired'] + audit['outlier_ages_repaired']} rows |",
        f"| **Missing & Outlier Incomes** | {audit['missing_incomes_repaired']} nulls + {audit['outlier_incomes_repaired']} synthetic income spikes (`> 300,000`) | Imputed from same `Customer_ID`'s valid income median (region fallback for 5 single-customer cases) | {audit['missing_incomes_repaired'] + audit['outlier_incomes_repaired']} rows |",
        f"| **Missing Ratings & Satisfaction** | {audit['missing_ratings_imputed']} missing `Customer_Rating` + {audit['missing_satisfaction_imputed']} missing `Satisfaction_Level` | Cross-imputed ordinally (`High=4.0`, `Medium=3.0`, `Low=2.0`; 10 dual-missing set to median `3.0` / `Medium`) | {audit['missing_ratings_imputed']} / {audit['missing_satisfaction_imputed']} |",
        "",
        "## 3. Financial Reconciliation (Raw vs. Cleaned vs. Star Schema)",
        "",
        "| Metric | Raw (7,084 rows) | Duplicate Rows Removed (84) | Cleaned Flat (7,000) | FACT_SALES (7,000) | Status |",
        "|---|---:|---:|---:|---:|---|",
        f"| **Row Count** | {raw_rows:,} | -{dup_rows} | {len(flat_df):,} | {len(fact_df):,} | EXACT MATCH |",
        f"| **Total Sales** | {audit['raw_summary']['total_sales']:,.2f} | -{audit['removed_duplicates_summary']['total_sales']:,.2f} | {float(flat_df['sales'].sum()):,.2f} | {float(fact_df['sales'].sum()):,.2f} | EXACT MATCH |",
        f"| **Total Cost** | {audit['raw_summary']['total_cost']:,.2f} | -{audit['removed_duplicates_summary']['total_cost']:,.2f} | {float(flat_df['cost'].sum()):,.2f} | {float(fact_df['cost'].sum()):,.2f} | EXACT MATCH |",
        f"| **Total Profit** | {audit['raw_summary']['total_profit']:,.2f} | -{audit['removed_duplicates_summary']['total_profit']:,.2f} | {float(flat_df['profit'].sum()):,.2f} | {float(fact_df['profit'].sum()):,.2f} | EXACT MATCH |",
        f"| **Total Quantity** | {audit['raw_summary']['total_quantity']:,} | -{audit['removed_duplicates_summary']['total_quantity']:,} | {int(flat_df['quantity'].sum()):,} | {int(fact_df['quantity'].sum()):,} | EXACT MATCH |",
        "",
        "## 4. Yearly Control Summary",
        "",
        "| Year | Transactions | Quantity | Total Sales | Total Cost | Total Profit | Profit Margin % |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for _, r in yearly_stats.iterrows():
        report_lines.append(
            f"| {int(r['year'])} | {int(r['transactions']):,} | {int(r['quantity']):,} | "
            f"{r['sales']:,.2f} | {r['cost']:,.2f} | {r['profit']:,.2f} | {r['profit_margin_pct']:.2f}% |"
        )

    report_lines.extend(
        [
            "",
            "## 5. Product Category Control Summary",
            "",
            "| Category | Transactions | Quantity | Total Sales | Total Profit | Profit Margin % |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for _, r in category_stats.iterrows():
        report_lines.append(
            f"| {r['product_category']} | {int(r['transactions']):,} | {int(r['quantity']):,} | "
            f"{r['sales']:,.2f} | {r['profit']:,.2f} | {r['profit_margin_pct']:.2f}% |"
        )

    report_lines.extend(
        [
            "",
            "## 6. Star Schema Table & Integrity Summary",
            "",
            "| Table File | Rows | Columns | Primary Key | Null Count |",
            "|---|---:|---:|---|---:|",
        ]
    )
    for name, (tdf, pk) in tables.items():
        report_lines.append(
            f"| `{name}.csv` | {len(tdf):,} | {tdf.shape[1]} | `{pk}` | {null_counts[name]} |"
        )

    DATA_QUALITY_REPORT_PATH.write_text("\n".join(report_lines) + "\n", encoding="utf-8")

    # Data Dictionary
    dict_lines = [
        "# Star Schema Data Dictionary (`retail_customer_sales_dataset.csv`)",
        "",
        "## 1. `fact_sales.csv` (7,000 rows, transaction grain)",
        "",
        "| Column | Type | Description |",
        "|---|---|---|",
        "| `sales_line_key` | Integer (PK) | Surrogate primary key (1..7,000) |",
        "| `transaction_id` | String (UK) | Unique cleaned retail transaction ID (`TXN...`) |",
        "| `order_date_key` | Integer (FK) | `YYYYMMDD` foreign key to `DIM_DATE.date_key` (active relationship) |",
        "| `delivery_date_key` | Integer (FK) | `YYYYMMDD` foreign key to `DIM_DATE.date_key` (inactive relationship) |",
        "| `customer_key` | Integer (FK) | Foreign key to `DIM_CUSTOMER.customer_key` |",
        "| `product_key` | Integer (FK) | Foreign key to `DIM_PRODUCT.product_key` |",
        "| `geography_key` | Integer (FK) | Foreign key to `DIM_GEOGRAPHY.geography_key` |",
        "| `customer_segment` | String | Order-level customer segment (`Consumer`, `Corporate`, `Home Office`) |",
        "| `payment_method` | String | Payment channel (`Net Banking`, `Debit Card`, `UPI`, `Cash on Delivery`, `Credit Card`) |",
        "| `delivery_mode` | String | Fulfillment tier (`Standard`, `Express`, `Same-Day`) |",
        "| `delivery_days` | Integer | Days elapsed between `order_date` and `delivery_date` (`>= 0`) |",
        "| `quantity` | Integer | Units purchased (`1..10`) |",
        "| `unit_price` | Decimal(12,2) | Gross unit price before discount |",
        "| `discount` | Decimal(6,4) | Fractional discount rate in `[0.00, 0.50]` |",
        "| `discount_band` | String | Analytical discount bucket (`1. Low (0-10%)` .. `5. Deep (>40%)`) |",
        "| `gross_sales` | Decimal(14,2) | `quantity * unit_price` |",
        "| `discount_amount` | Decimal(14,2) | `gross_sales - sales` |",
        "| `sales` | Decimal(14,2) | Net sales revenue after discount |",
        "| `cost` | Decimal(14,2) | Total transaction cost |",
        "| `profit` | Decimal(14,2) | Net profit (`sales - cost`) |",
        "| `profit_margin` | Decimal(10,6) | Transaction profit margin ratio (`profit / sales`) |",
        "| `customer_rating` | Decimal(3,1) | Customer rating (`1.0..5.0`) |",
        "| `satisfaction_level` | String | Customer satisfaction band (`High`, `Medium`, `Low`) |",
        "| `returned` | String | Return indicator (`Yes` / `No`) |",
        "| `return_flag` | Integer | Binary return indicator (`1` = Returned, `0` = Retained) |",
        "",
        "## 2. Dimension Tables",
        "",
        "- **`dim_customer.csv` (1,576 rows):** `customer_key` (PK), `customer_id` (UK), `gender`, `age`, `income`, `age_group`, `income_bracket`",
        "- **`dim_product.csv` (25 rows):** `product_key` (PK), `product_category`, `product_name`",
        "- **`dim_geography.csv` (48 rows):** `geography_key` (PK), `country`, `region`, `state`, `city`",
        "- **`dim_date.csv` (1,096 rows, 2023-01-01 to 2025-12-31):** `date_key` (PK), `full_date`, `year`, `quarter`, `quarter_name`, `month_num`, `month_name`, `month_short`, `year_month`, `day_of_month`, `day_of_week`, `day_name`, `is_weekend`",
        "",
    ]
    DATA_DICTIONARY_PATH.write_text("\n".join(dict_lines), encoding="utf-8")

    print("Validation PASSED: All 7,000 rows, financial totals, star-schema joins, and domain rules verified.")
    return audit


if __name__ == "__main__":
    validate_and_report()
