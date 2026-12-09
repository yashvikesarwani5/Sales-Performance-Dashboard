"""Data cleaning and star-schema normalization pipeline for Sample Superstore."""

from __future__ import annotations

import json
import re
from typing import Any

import pandas as pd

from src.config import (
    CLEANED_FLAT_PATH,
    DATA_PROCESSED_DIR,
    DIM_CUSTOMER_PATH,
    DIM_DATE_PATH,
    DIM_GEOGRAPHY_PATH,
    DIM_PRODUCT_PATH,
    FACT_SALES_PATH,
    RAW_ENCODING,
    RAW_FILE_PATH,
    RECONCILIATION_JSON_PATH,
)

COLUMN_RENAME_MAP = {
    "Row ID": "row_id",
    "Order ID": "order_id",
    "Order Date": "order_date",
    "Ship Date": "ship_date",
    "Ship Mode": "ship_mode",
    "Customer ID": "customer_id",
    "Customer Name": "customer_name",
    "Segment": "segment",
    "Country": "country",
    "City": "city",
    "State": "state",
    "Postal Code": "postal_code",
    "Region": "region",
    "Product ID": "product_id",
    "Category": "category",
    "Sub-Category": "sub_category",
    "Product Name": "product_name",
    "Sales": "sales",
    "Quantity": "quantity",
    "Discount": "discount",
    "Profit": "profit",
}


def _normalize_text(series: pd.Series) -> pd.Series:
    """Trim leading/trailing whitespace and collapse repeated internal spaces."""
    return series.astype(str).str.strip().str.replace(r"\s+", " ", regex=True)


def load_raw_data() -> pd.DataFrame:
    """Load the immutable raw Sample Superstore CSV file."""
    if not RAW_FILE_PATH.exists():
        raise FileNotFoundError(f"Raw dataset not found at {RAW_FILE_PATH}")
    return pd.read_csv(RAW_FILE_PATH, encoding=RAW_ENCODING)


def compute_metrics_summary(df: pd.DataFrame, sales_col: str = "sales") -> dict[str, Any]:
    """Compute exact row count and financial totals for reconciliation."""
    qty_col = "quantity" if "quantity" in df.columns else "Quantity"
    disc_col = "discount" if "discount" in df.columns else "Discount"
    prof_col = "profit" if "profit" in df.columns else "Profit"
    return {
        "row_count": int(len(df)),
        "total_sales": round(float(df[sales_col].sum()), 4),
        "total_profit": round(float(df[prof_col].sum()), 4),
        "total_quantity": int(df[qty_col].sum()),
        "total_discount_sum": round(float(df[disc_col].sum()), 4),
    }


def clean_superstore_data(raw_df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Clean raw Superstore dataframe and return (cleaned_df, audit_metadata)."""
    raw_summary = compute_metrics_summary(raw_df, sales_col="Sales")

    df = raw_df.rename(columns=COLUMN_RENAME_MAP).copy()

    # Standardize text columns and count whitespace fixes
    text_cols = [
        "order_id",
        "ship_mode",
        "customer_id",
        "customer_name",
        "segment",
        "country",
        "city",
        "state",
        "region",
        "product_id",
        "category",
        "sub_category",
        "product_name",
    ]
    whitespace_fixes: dict[str, int] = {}
    for col in text_cols:
        original = df[col].astype(str)
        cleaned = _normalize_text(original)
        changed = int((original != cleaned).sum())
        if changed > 0:
            whitespace_fixes[col] = changed
        df[col] = cleaned

    # Preserve leading zeros in 5-digit US ZIP codes
    four_digit_zips = int((df["postal_code"] < 10000).sum())
    df["postal_code"] = df["postal_code"].astype(int).astype(str).str.zfill(5)

    # Parse dates explicitly
    df["order_date"] = pd.to_datetime(df["order_date"], format="%m/%d/%Y")
    df["ship_date"] = pd.to_datetime(df["ship_date"], format="%m/%d/%Y")

    # Validate logical date ordering
    invalid_ship_dates = int((df["ship_date"] < df["order_date"]).sum())
    if invalid_ship_dates > 0:
        raise ValueError(f"Found {invalid_ship_dates} rows where ship_date < order_date")

    # Identify and remove exact business duplicate rows (excluding row_id)
    business_cols = [c for c in df.columns if c != "row_id"]
    dup_mask = df.duplicated(subset=business_cols, keep="first")
    removed_dups = df[dup_mask].copy()
    removed_summary = compute_metrics_summary(removed_dups, sales_col="sales")
    removed_records = removed_dups[
        ["row_id", "order_id", "order_date", "customer_id", "product_id", "sales", "quantity", "discount", "profit"]
    ].copy()
    removed_records["order_date"] = removed_records["order_date"].dt.strftime("%Y-%m-%d")

    df = df[~dup_mask].copy().reset_index(drop=True)

    # Enforce numeric precision and types
    df["row_id"] = df["row_id"].astype(int)
    df["quantity"] = df["quantity"].astype(int)
    df["sales"] = df["sales"].astype(float).round(4)
    df["discount"] = df["discount"].astype(float).round(4)
    df["profit"] = df["profit"].astype(float).round(4)

    # Derived analytical metrics (without altering raw sales/profit values)
    df["shipping_days"] = (df["ship_date"] - df["order_date"]).dt.days.astype(int)
    df["cost_amount"] = (df["sales"] - df["profit"]).round(4)
    df["gross_sales"] = (df["sales"] / (1.0 - df["discount"])).round(4)
    df["discount_amount"] = (df["gross_sales"] - df["sales"]).round(4)
    df["profit_margin"] = (df["profit"] / df["sales"]).round(6)

    cleaned_summary = compute_metrics_summary(df, sales_col="sales")

    # Multi-product-name cardinality note for dim_product design
    pid_multi_names = int((df.groupby("product_id")["product_name"].nunique() > 1).sum())
    pname_multi_pids = int((df.groupby("product_name")["product_id"].nunique() > 1).sum())
    same_order_product_split_lines = int(df.duplicated(subset=["order_id", "product_id"], keep=False).sum())

    audit = {
        "raw_summary": raw_summary,
        "removed_duplicates_summary": removed_summary,
        "removed_duplicate_rows": removed_records.to_dict(orient="records"),
        "cleaned_summary": cleaned_summary,
        "whitespace_fixes": whitespace_fixes,
        "four_digit_postal_codes_padded": four_digit_zips,
        "invalid_ship_dates": invalid_ship_dates,
        "order_date_min": df["order_date"].min().strftime("%Y-%m-%d"),
        "order_date_max": df["order_date"].max().strftime("%Y-%m-%d"),
        "ship_date_min": df["ship_date"].min().strftime("%Y-%m-%d"),
        "ship_date_max": df["ship_date"].max().strftime("%Y-%m-%d"),
        "unique_orders": int(df["order_id"].nunique()),
        "unique_customers": int(df["customer_id"].nunique()),
        "unique_product_ids": int(df["product_id"].nunique()),
        "unique_product_skus": int(df[["product_id", "category", "sub_category", "product_name"]].drop_duplicates().shape[0]),
        "product_ids_with_multiple_names": pid_multi_names,
        "product_names_with_multiple_ids": pname_multi_pids,
        "same_order_product_split_lines": same_order_product_split_lines,
        "unique_geographies": int(df[["country", "region", "state", "city", "postal_code"]].drop_duplicates().shape[0]),
        "negative_profit_lines": int((df["profit"] < 0).sum()),
        "zero_discount_lines": int((df["discount"] == 0).sum()),
    }
    return df, audit


def build_star_schema(
    df: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Normalize cleaned flat dataframe into Oracle/Power BI star-schema tables."""
    # 1. dim_customer
    dim_customer = (
        df[["customer_id", "customer_name", "segment"]]
        .drop_duplicates()
        .sort_values("customer_id")
        .reset_index(drop=True)
    )
    dim_customer.insert(0, "customer_key", range(1, len(dim_customer) + 1))

    # 2. dim_product (surrogate key resolves the 32 product_ids with multiple names)
    dim_product = (
        df[["product_id", "category", "sub_category", "product_name"]]
        .drop_duplicates()
        .sort_values(["category", "sub_category", "product_id", "product_name"])
        .reset_index(drop=True)
    )
    dim_product.insert(0, "product_key", range(1, len(dim_product) + 1))

    # 3. dim_geography
    dim_geography = (
        df[["country", "region", "state", "city", "postal_code"]]
        .drop_duplicates()
        .sort_values(["country", "region", "state", "city", "postal_code"])
        .reset_index(drop=True)
    )
    dim_geography.insert(0, "geography_key", range(1, len(dim_geography) + 1))

    # 4. dim_date (full continuous calendar years for Power BI time intelligence)
    min_year = int(df["order_date"].dt.year.min())
    max_year = int(max(df["order_date"].dt.year.max(), df["ship_date"].dt.year.max()))
    date_range = pd.date_range(f"{min_year}-01-01", f"{max_year}-12-31", freq="D")
    dim_date = pd.DataFrame({"full_date": date_range})
    dim_date["date_key"] = dim_date["full_date"].dt.strftime("%Y%m%d").astype(int)
    dim_date["year"] = dim_date["full_date"].dt.year.astype(int)
    dim_date["quarter"] = dim_date["full_date"].dt.quarter.astype(int)
    dim_date["quarter_name"] = "Q" + dim_date["quarter"].astype(str)
    dim_date["month_num"] = dim_date["full_date"].dt.month.astype(int)
    dim_date["month_name"] = dim_date["full_date"].dt.strftime("%B")
    dim_date["month_short"] = dim_date["full_date"].dt.strftime("%b")
    dim_date["year_month"] = dim_date["full_date"].dt.strftime("%Y-%m")
    dim_date["day_of_month"] = dim_date["full_date"].dt.day.astype(int)
    dim_date["day_of_week"] = (dim_date["full_date"].dt.day_of_week + 1).astype(int)  # 1=Mon .. 7=Sun
    dim_date["day_name"] = dim_date["full_date"].dt.strftime("%A")
    dim_date["is_weekend"] = dim_date["day_of_week"].isin([6, 7]).astype(int)
    dim_date["full_date"] = dim_date["full_date"].dt.strftime("%Y-%m-%d")
    dim_date = dim_date[
        [
            "date_key",
            "full_date",
            "year",
            "quarter",
            "quarter_name",
            "month_num",
            "month_name",
            "month_short",
            "year_month",
            "day_of_month",
            "day_of_week",
            "day_name",
            "is_weekend",
        ]
    ]

    # 5. fact_sales
    fact = df.merge(
        dim_customer,
        on=["customer_id", "customer_name", "segment"],
        how="left",
        validate="many_to_one",
    )
    fact = fact.merge(
        dim_product,
        on=["product_id", "category", "sub_category", "product_name"],
        how="left",
        validate="many_to_one",
    )
    fact = fact.merge(
        dim_geography,
        on=["country", "region", "state", "city", "postal_code"],
        how="left",
        validate="many_to_one",
    )
    fact["order_date_key"] = fact["order_date"].dt.strftime("%Y%m%d").astype(int)
    fact["ship_date_key"] = fact["ship_date"].dt.strftime("%Y%m%d").astype(int)

    fact = fact.sort_values("row_id").reset_index(drop=True)
    fact.insert(0, "sales_line_key", range(1, len(fact) + 1))

    fact_sales = fact[
        [
            "sales_line_key",
            "row_id",
            "order_id",
            "order_date_key",
            "ship_date_key",
            "ship_mode",
            "customer_key",
            "product_key",
            "geography_key",
            "sales",
            "quantity",
            "discount",
            "profit",
            "cost_amount",
            "gross_sales",
            "discount_amount",
            "profit_margin",
            "shipping_days",
        ]
    ].copy()

    return fact_sales, dim_customer, dim_product, dim_geography, dim_date


def run_cleaning_pipeline() -> dict[str, Any]:
    """Execute full ETL cleaning pipeline and write processed CSV artifacts."""
    DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    raw_df = load_raw_data()
    cleaned_df, audit = clean_superstore_data(raw_df)

    # Format dates as ISO strings for flat CSV export
    cleaned_export = cleaned_df.copy()
    cleaned_export["order_date"] = cleaned_export["order_date"].dt.strftime("%Y-%m-%d")
    cleaned_export["ship_date"] = cleaned_export["ship_date"].dt.strftime("%Y-%m-%d")
    cleaned_export.to_csv(CLEANED_FLAT_PATH, index=False, encoding="utf-8")

    fact_sales, dim_customer, dim_product, dim_geography, dim_date = build_star_schema(cleaned_df)

    dim_customer.to_csv(DIM_CUSTOMER_PATH, index=False, encoding="utf-8")
    dim_product.to_csv(DIM_PRODUCT_PATH, index=False, encoding="utf-8")
    dim_geography.to_csv(DIM_GEOGRAPHY_PATH, index=False, encoding="utf-8")
    dim_date.to_csv(DIM_DATE_PATH, index=False, encoding="utf-8")
    fact_sales.to_csv(FACT_SALES_PATH, index=False, encoding="utf-8")

    audit["star_schema_counts"] = {
        "fact_sales": int(len(fact_sales)),
        "dim_customer": int(len(dim_customer)),
        "dim_product": int(len(dim_product)),
        "dim_geography": int(len(dim_geography)),
        "dim_date": int(len(dim_date)),
    }
    audit["fact_summary"] = compute_metrics_summary(fact_sales, sales_col="sales")

    RECONCILIATION_JSON_PATH.write_text(json.dumps(audit, indent=2), encoding="utf-8")
    print(
        f"Cleaning complete: {audit['raw_summary']['row_count']} raw rows -> "
        f"{audit['cleaned_summary']['row_count']} cleaned rows "
        f"(Sales: ${audit['cleaned_summary']['total_sales']:,.4f}, "
        f"Profit: ${audit['cleaned_summary']['total_profit']:,.4f})"
    )
    return audit


if __name__ == "__main__":
    run_cleaning_pipeline()
