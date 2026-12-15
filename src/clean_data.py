"""Data cleaning and star-schema normalization pipeline for retail_customer_sales_dataset.csv."""

from __future__ import annotations

import json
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
    SUBMISSION_CLEANED_PATH,
    SUBMISSION_DIR,
)

COLUMN_RENAME_MAP = {
    "Transaction_ID": "transaction_id",
    "Customer_ID": "customer_id",
    "Order_Date": "order_date",
    "Delivery_Date": "delivery_date",
    "Age": "age",
    "Gender": "gender",
    "Income": "income",
    "Region": "region",
    "State": "state",
    "City": "city",
    "Customer_Segment": "customer_segment",
    "Product_Category": "product_category",
    "Product": "product_name",
    "Quantity": "quantity",
    "Unit_Price": "unit_price",
    "Discount": "discount",
    "Sales": "sales",
    "Cost": "cost",
    "Profit": "profit",
    "Payment_Method": "payment_method",
    "Delivery_Mode": "delivery_mode",
    "Customer_Rating": "customer_rating",
    "Satisfaction_Level": "satisfaction_level",
    "Returned": "returned",
}

GENDER_CANONICAL_MAP = {
    "m": "Male",
    "male": "Male",
    "f": "Female",
    "female": "Female",
}

REGION_CANONICAL_MAP = {
    "north": "North",
    "nort": "North",
    "south": "South",
    "sth": "South",
    "east": "East",
    "west": "West",
}

DATE_FORMATS = ("%Y-%m-%d", "%d-%b-%Y", "%d/%m/%Y", "%m-%d-%Y", "%m/%d/%Y")


def _normalize_text(series: pd.Series) -> pd.Series:
    """Trim leading/trailing whitespace and collapse repeated spaces while preserving NaNs."""
    return series.where(
        series.isna(),
        series.astype(str).str.strip().str.replace(r"\s+", " ", regex=True),
    )


def _parse_mixed_date(val: Any) -> pd.Timestamp:
    """Parse mixed date string formats into pandas Timestamp (NaT for missing)."""
    if pd.isna(val):
        return pd.NaT
    text = str(val).strip()
    if not text:
        return pd.NaT
    for fmt in DATE_FORMATS:
        try:
            return pd.to_datetime(text, format=fmt)
        except ValueError:
            continue
    raise ValueError(f"Unparseable date string encountered: {val!r}")


def _assign_age_group(age: int) -> str:
    if age <= 25:
        return "18-25"
    if age <= 35:
        return "26-35"
    if age <= 45:
        return "36-45"
    if age <= 55:
        return "46-55"
    return "56+"


def _assign_income_bracket(income: float) -> str:
    if income < 35000:
        return "Under 35K"
    if income < 60000:
        return "35K-60K"
    if income < 90000:
        return "60K-90K"
    return "90K+"


def _assign_discount_band(discount: float) -> str:
    if discount <= 0.10:
        return "1. Low (0-10%)"
    if discount <= 0.20:
        return "2. Moderate (11-20%)"
    if discount <= 0.30:
        return "3. Medium-High (21-30%)"
    if discount <= 0.40:
        return "4. High (31-40%)"
    return "5. Deep (>40%)"


def load_raw_data() -> pd.DataFrame:
    """Load the unmodified raw retail customer sales CSV file."""
    if not RAW_FILE_PATH.exists():
        raise FileNotFoundError(f"Raw dataset not found at {RAW_FILE_PATH}")
    return pd.read_csv(RAW_FILE_PATH, encoding=RAW_ENCODING)


def compute_metrics_summary(df: pd.DataFrame) -> dict[str, Any]:
    """Compute exact row count and financial totals for reconciliation."""
    s_col = "sales" if "sales" in df.columns else "Sales"
    c_col = "cost" if "cost" in df.columns else "Cost"
    p_col = "profit" if "profit" in df.columns else "Profit"
    q_col = "quantity" if "quantity" in df.columns else "Quantity"
    return {
        "row_count": int(len(df)),
        "total_sales": round(float(df[s_col].sum()), 2),
        "total_cost": round(float(df[c_col].sum()), 2),
        "total_profit": round(float(df[p_col].sum()), 2),
        "total_quantity": int(df[q_col].sum()),
    }


def clean_retail_data(raw_df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Clean raw retail dataset and return (cleaned_df, audit_metadata)."""
    raw_summary = compute_metrics_summary(raw_df)
    raw_nulls = {k: int(v) for k, v in raw_df.isna().sum().items() if int(v) > 0}
    raw_exact_dupes = int(raw_df.duplicated().sum())

    df = raw_df.rename(columns=COLUMN_RENAME_MAP).copy()

    # 1. Trim whitespace on string columns
    str_cols = [
        "transaction_id",
        "customer_id",
        "order_date",
        "delivery_date",
        "gender",
        "region",
        "state",
        "city",
        "customer_segment",
        "product_category",
        "product_name",
        "payment_method",
        "delivery_mode",
        "satisfaction_level",
        "returned",
    ]
    for col in str_cols:
        df[col] = _normalize_text(df[col])

    # 2. Standardize inconsistent categorical labels (Gender & Region)
    gender_non_canonical = int((~df["gender"].isin(["Male", "Female"])).sum())
    df["gender"] = df["gender"].str.lower().map(GENDER_CANONICAL_MAP)
    if df["gender"].isna().any():
        raise ValueError("Unrecognized gender label after normalization.")

    region_non_canonical = int((~df["region"].isin(["North", "South", "East", "West"])).sum())
    df["region"] = df["region"].str.lower().map(REGION_CANONICAL_MAP)
    if df["region"].isna().any():
        raise ValueError("Unrecognized region label after normalization.")

    # 3. Standardize mixed Order_Date and Delivery_Date formats
    non_iso_order_dates = int((~df["order_date"].str.match(r"^\d{4}-\d{2}-\d{2}$")).sum())
    non_iso_delivery_dates = int(
        (df["delivery_date"].notna() & ~df["delivery_date"].astype(str).str.match(r"^\d{4}-\d{2}-\d{2}$")).sum()
    )
    df["order_date"] = df["order_date"].map(_parse_mixed_date)
    df["delivery_date"] = df["delivery_date"].map(_parse_mixed_date)

    # 4. Deduplicate on Transaction_ID after canonicalizing formatting
    dup_mask = df.duplicated(subset=["transaction_id"], keep="first")
    removed_dupes_df = df.loc[dup_mask].copy()
    removed_summary = compute_metrics_summary(removed_dupes_df)
    df = df.loc[~dup_mask].copy().reset_index(drop=True)

    # 5. Repair missing or inverted Delivery_Date using Delivery_Mode median lead time
    raw_lead_days = (df["delivery_date"] - df["order_date"]).dt.days
    missing_delivery_dates = int(df["delivery_date"].isna().sum())
    inverted_delivery_dates = int((raw_lead_days < 0).sum())
    mode_medians = (
        raw_lead_days[raw_lead_days >= 0]
        .groupby(df.loc[raw_lead_days >= 0, "delivery_mode"])
        .median()
        .round()
        .astype(int)
        .to_dict()
    )
    bad_deliv_mask = df["delivery_date"].isna() | (raw_lead_days < 0)
    df.loc[bad_deliv_mask, "delivery_date"] = df.loc[bad_deliv_mask, "order_date"] + pd.to_timedelta(
        df.loc[bad_deliv_mask, "delivery_mode"].map(mode_medians),
        unit="D",
    )
    df["delivery_days"] = (df["delivery_date"] - df["order_date"]).dt.days.astype(int)

    # 6. Recover missing or invalid Discount (< 0 or >= 1) via Sales = Quantity * Unit_Price * (1 - Discount)
    missing_discounts = int(df["discount"].isna().sum())
    invalid_discounts = int(((df["discount"] < 0) | (df["discount"] >= 1)).sum())
    bad_disc_mask = df["discount"].isna() | (df["discount"] < 0) | (df["discount"] >= 1)
    df.loc[bad_disc_mask, "discount"] = (
        1.0 - (df.loc[bad_disc_mask, "sales"] / (df.loc[bad_disc_mask, "quantity"] * df.loc[bad_disc_mask, "unit_price"]))
    ).round(2)

    # 7. Repair missing or outlier Age (< 18 or > 95) from Customer_ID valid age
    missing_ages = int(df["age"].isna().sum())
    invalid_ages = int(((df["age"] < 18) | (df["age"] > 95)).sum())
    bad_age_mask = df["age"].isna() | (df["age"] < 18) | (df["age"] > 95)
    valid_age_by_cust = df.loc[~bad_age_mask].groupby("customer_id")["age"].median()
    df.loc[bad_age_mask, "age"] = df.loc[bad_age_mask, "customer_id"].map(valid_age_by_cust)
    df["age"] = df["age"].fillna(df["age"].median()).round().astype(int)

    # 8. Repair missing or corrupted Income spikes (> 300,000 synthetic outliers)
    missing_incomes = int(df["income"].isna().sum())
    outlier_incomes = int((df["income"] > 300000).sum())
    bad_inc_mask = df["income"].isna() | (df["income"] > 300000)
    valid_inc_by_cust = df.loc[~bad_inc_mask].groupby("customer_id")["income"].median()
    df.loc[bad_inc_mask, "income"] = df.loc[bad_inc_mask, "customer_id"].map(valid_inc_by_cust)
    reg_inc_median = df.loc[~bad_inc_mask].groupby("region")["income"].median()
    df["income"] = df["income"].fillna(df["region"].map(reg_inc_median)).round(2)

    # 9. Repair missing Customer_Rating and Satisfaction_Level cross-consistent ordinally
    missing_ratings = int(df["customer_rating"].isna().sum())
    missing_satisfaction = int(df["satisfaction_level"].isna().sum())
    sat_to_rating = {"High": 4.0, "Medium": 3.0, "Low": 2.0}
    mask_r_from_s = df["customer_rating"].isna() & df["satisfaction_level"].notna()
    df.loc[mask_r_from_s, "customer_rating"] = df.loc[mask_r_from_s, "satisfaction_level"].map(sat_to_rating)
    df["customer_rating"] = df["customer_rating"].fillna(3.0).round(1)

    mask_s_from_r = df["satisfaction_level"].isna()
    df.loc[mask_s_from_r, "satisfaction_level"] = df.loc[mask_s_from_r, "customer_rating"].apply(
        lambda r: "High" if r >= 4.0 else ("Medium" if r >= 3.0 else "Low")
    )

    # 10. Derived analytical columns
    df["country"] = "India"
    df["quantity"] = df["quantity"].astype(int)
    df["unit_price"] = df["unit_price"].round(2)
    df["discount"] = df["discount"].round(2)
    df["sales"] = df["sales"].round(2)
    df["cost"] = df["cost"].round(2)
    df["profit"] = df["profit"].round(2)
    df["gross_sales"] = (df["quantity"] * df["unit_price"]).round(2)
    df["discount_amount"] = (df["gross_sales"] - df["sales"]).round(2)
    df["profit_margin"] = (df["profit"] / df["sales"]).round(6)
    df["return_flag"] = (df["returned"] == "Yes").astype(int)
    df["age_group"] = df["age"].map(_assign_age_group)
    df["income_bracket"] = df["income"].map(_assign_income_bracket)
    df["discount_band"] = df["discount"].map(_assign_discount_band)

    # Sort chronologically by order_date, transaction_id for determinism
    df = df.sort_values(["order_date", "transaction_id"]).reset_index(drop=True)
    cleaned_summary = compute_metrics_summary(df)

    audit: dict[str, Any] = {
        "raw_summary": raw_summary,
        "raw_nulls": raw_nulls,
        "raw_exact_duplicates": raw_exact_dupes,
        "removed_duplicates_summary": removed_summary,
        "near_duplicates_removed": int(len(removed_dupes_df) - raw_exact_dupes),
        "cleaned_summary": cleaned_summary,
        "gender_standardized_rows": gender_non_canonical,
        "region_standardized_rows": region_non_canonical,
        "non_iso_order_dates_parsed": non_iso_order_dates,
        "non_iso_delivery_dates_parsed": non_iso_delivery_dates,
        "missing_delivery_dates_imputed": missing_delivery_dates,
        "inverted_delivery_dates_repaired": inverted_delivery_dates,
        "delivery_mode_median_days": mode_medians,
        "missing_discounts_recovered": missing_discounts,
        "invalid_discounts_recovered": invalid_discounts,
        "missing_ages_repaired": missing_ages,
        "outlier_ages_repaired": invalid_ages,
        "missing_incomes_repaired": missing_incomes,
        "outlier_incomes_repaired": outlier_incomes,
        "missing_ratings_imputed": missing_ratings,
        "missing_satisfaction_imputed": missing_satisfaction,
        "order_date_min": df["order_date"].min().strftime("%Y-%m-%d"),
        "order_date_max": df["order_date"].max().strftime("%Y-%m-%d"),
        "delivery_date_min": df["delivery_date"].min().strftime("%Y-%m-%d"),
        "delivery_date_max": df["delivery_date"].max().strftime("%Y-%m-%d"),
        "unique_transactions": int(df["transaction_id"].nunique()),
        "unique_customers": int(df["customer_id"].nunique()),
        "unique_products": int(df["product_name"].nunique()),
        "unique_categories": int(df["product_category"].nunique()),
        "unique_geographies": int(df.groupby(["country", "region", "state", "city"]).ngroups),
        "returned_transactions": int((df["returned"] == "Yes").sum()),
        "return_rate_pct": round(float((df["returned"] == "Yes").mean() * 100), 2),
        "avg_customer_rating": round(float(df["customer_rating"].mean()), 2),
        "overall_profit_margin_pct": round(float(df["profit"].sum() / df["sales"].sum() * 100), 2),
    }
    return df, audit


def build_star_schema(cleaned_df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Normalize cleaned transaction data into a 5-table Kimball Star Schema."""
    # 1. DIM_CUSTOMER (1 row per unique customer_id; Customer_Segment lives on FACT_SALES)
    dim_customer = (
        cleaned_df[["customer_id", "gender", "age", "income", "age_group", "income_bracket"]]
        .drop_duplicates(subset=["customer_id"], keep="first")
        .sort_values("customer_id")
        .reset_index(drop=True)
    )
    dim_customer.insert(0, "customer_key", range(1, len(dim_customer) + 1))

    # 2. DIM_PRODUCT
    dim_product = (
        cleaned_df[["product_category", "product_name"]]
        .drop_duplicates()
        .sort_values(["product_category", "product_name"])
        .reset_index(drop=True)
    )
    dim_product.insert(0, "product_key", range(1, len(dim_product) + 1))

    # 3. DIM_GEOGRAPHY
    dim_geography = (
        cleaned_df[["country", "region", "state", "city"]]
        .drop_duplicates()
        .sort_values(["region", "state", "city"])
        .reset_index(drop=True)
    )
    dim_geography.insert(0, "geography_key", range(1, len(dim_geography) + 1))

    # 4. DIM_DATE (continuous daily calendar spanning 2023-01-01 to 2025-12-31)
    min_year = int(cleaned_df["order_date"].dt.year.min())
    max_year = int(max(cleaned_df["order_date"].dt.year.max(), cleaned_df["delivery_date"].dt.year.max()))
    all_dates = pd.date_range(start=f"{min_year}-01-01", end=f"{max_year}-12-31", freq="D")
    dim_date = pd.DataFrame(
        {
            "date_key": all_dates.strftime("%Y%m%d").astype(int),
            "full_date": all_dates.strftime("%Y-%m-%d"),
            "year": all_dates.year,
            "quarter": all_dates.quarter,
            "quarter_name": "Q" + all_dates.quarter.astype(str),
            "month_num": all_dates.month,
            "month_name": all_dates.strftime("%B"),
            "month_short": all_dates.strftime("%b"),
            "year_month": all_dates.strftime("%Y-%m"),
            "day_of_month": all_dates.day,
            "day_of_week": all_dates.day_of_week + 1,
            "day_name": all_dates.strftime("%A"),
            "is_weekend": all_dates.day_of_week.isin([5, 6]).astype(int),
        }
    )

    # 5. FACT_SALES
    fact_merged = (
        cleaned_df.merge(dim_customer[["customer_key", "customer_id"]], on="customer_id", how="left")
        .merge(dim_product, on=["product_category", "product_name"], how="left")
        .merge(dim_geography, on=["country", "region", "state", "city"], how="left")
    )
    fact_merged["order_date_key"] = fact_merged["order_date"].dt.strftime("%Y%m%d").astype(int)
    fact_merged["delivery_date_key"] = fact_merged["delivery_date"].dt.strftime("%Y%m%d").astype(int)

    fact_sales = pd.DataFrame(
        {
            "sales_line_key": range(1, len(fact_merged) + 1),
            "transaction_id": fact_merged["transaction_id"],
            "order_date_key": fact_merged["order_date_key"],
            "delivery_date_key": fact_merged["delivery_date_key"],
            "customer_key": fact_merged["customer_key"].astype(int),
            "product_key": fact_merged["product_key"].astype(int),
            "geography_key": fact_merged["geography_key"].astype(int),
            "customer_segment": fact_merged["customer_segment"],
            "payment_method": fact_merged["payment_method"],
            "delivery_mode": fact_merged["delivery_mode"],
            "delivery_days": fact_merged["delivery_days"].astype(int),
            "quantity": fact_merged["quantity"].astype(int),
            "unit_price": fact_merged["unit_price"],
            "discount": fact_merged["discount"],
            "discount_band": fact_merged["discount_band"],
            "gross_sales": fact_merged["gross_sales"],
            "discount_amount": fact_merged["discount_amount"],
            "sales": fact_merged["sales"],
            "cost": fact_merged["cost"],
            "profit": fact_merged["profit"],
            "profit_margin": fact_merged["profit_margin"],
            "customer_rating": fact_merged["customer_rating"],
            "satisfaction_level": fact_merged["satisfaction_level"],
            "returned": fact_merged["returned"],
            "return_flag": fact_merged["return_flag"].astype(int),
        }
    )

    return {
        "dim_customer": dim_customer,
        "dim_product": dim_product,
        "dim_geography": dim_geography,
        "dim_date": dim_date,
        "fact_sales": fact_sales,
    }


def run_cleaning_pipeline() -> dict[str, Any]:
    """Execute end-to-end data cleaning, star-schema export, and submission CSV export."""
    DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    SUBMISSION_DIR.mkdir(parents=True, exist_ok=True)

    raw_df = load_raw_data()
    cleaned_df, audit = clean_retail_data(raw_df)
    star_tables = build_star_schema(cleaned_df)

    flat_out = cleaned_df.copy()
    flat_out["order_date"] = flat_out["order_date"].dt.strftime("%Y-%m-%d")
    flat_out["delivery_date"] = flat_out["delivery_date"].dt.strftime("%Y-%m-%d")
    flat_cols = [
        "transaction_id",
        "customer_id",
        "order_date",
        "delivery_date",
        "delivery_days",
        "age",
        "age_group",
        "gender",
        "income",
        "income_bracket",
        "country",
        "region",
        "state",
        "city",
        "customer_segment",
        "product_category",
        "product_name",
        "quantity",
        "unit_price",
        "discount",
        "discount_band",
        "gross_sales",
        "discount_amount",
        "sales",
        "cost",
        "profit",
        "profit_margin",
        "payment_method",
        "delivery_mode",
        "customer_rating",
        "satisfaction_level",
        "returned",
        "return_flag",
    ]
    flat_out = flat_out[flat_cols]
    flat_out.to_csv(CLEANED_FLAT_PATH, index=False, encoding="utf-8")
    flat_out.to_csv(SUBMISSION_CLEANED_PATH, index=False, encoding="utf-8")

    star_tables["dim_customer"].to_csv(DIM_CUSTOMER_PATH, index=False, encoding="utf-8")
    star_tables["dim_product"].to_csv(DIM_PRODUCT_PATH, index=False, encoding="utf-8")
    star_tables["dim_geography"].to_csv(DIM_GEOGRAPHY_PATH, index=False, encoding="utf-8")
    star_tables["dim_date"].to_csv(DIM_DATE_PATH, index=False, encoding="utf-8")
    star_tables["fact_sales"].to_csv(FACT_SALES_PATH, index=False, encoding="utf-8")

    audit["star_schema_counts"] = {name: int(len(tbl)) for name, tbl in star_tables.items()}
    audit["fact_summary"] = compute_metrics_summary(star_tables["fact_sales"])
    RECONCILIATION_JSON_PATH.write_text(json.dumps(audit, indent=2), encoding="utf-8")

    print(
        f"ETL complete: {audit['raw_summary']['row_count']} raw -> "
        f"{audit['cleaned_summary']['row_count']} cleaned rows | "
        f"Sales: {audit['cleaned_summary']['total_sales']:,.2f} | "
        f"Profit: {audit['cleaned_summary']['total_profit']:,.2f} | "
        f"Qty: {audit['cleaned_summary']['total_quantity']:,}"
    )
    return audit


if __name__ == "__main__":
    run_cleaning_pipeline()
