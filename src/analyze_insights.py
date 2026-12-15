"""Compute verified business insights from processed star-schema CSVs and write docs."""

from __future__ import annotations

import pandas as pd

from src.config import (
    BUSINESS_INSIGHTS_PATH,
    DIM_CUSTOMER_PATH,
    DIM_DATE_PATH,
    DIM_GEOGRAPHY_PATH,
    DIM_PRODUCT_PATH,
    DOCS_DIR,
    FACT_SALES_PATH,
    KPI_DEFINITIONS_PATH,
)


def compute_all_insights() -> dict[str, pd.DataFrame]:
    """Load star-schema CSVs, compute analytical aggregations, and refresh insight docs."""
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    fact = pd.read_csv(FACT_SALES_PATH)
    cust = pd.read_csv(DIM_CUSTOMER_PATH)
    prod = pd.read_csv(DIM_PRODUCT_PATH)
    geo = pd.read_csv(DIM_GEOGRAPHY_PATH)
    dt = pd.read_csv(DIM_DATE_PATH)

    df = (
        fact.merge(cust, on="customer_key")
        .merge(prod, on="product_key")
        .merge(geo, on="geography_key")
        .merge(dt, left_on="order_date_key", right_on="date_key")
    )

    total_txns = int(df["transaction_id"].nunique())
    total_custs = int(df["customer_key"].nunique())
    total_prods = int(df["product_key"].nunique())
    total_qty = int(df["quantity"].sum())
    total_sales = float(df["sales"].sum())
    total_cost = float(df["cost"].sum())
    total_profit = float(df["profit"].sum())
    margin_pct = total_profit / total_sales * 100.0
    aov = total_sales / total_txns
    avg_disc_pct = float(df["discount"].mean() * 100.0)
    avg_rating = float(df["customer_rating"].mean())
    avg_deliv_days = float(df["delivery_days"].mean())
    returned_txns = int(df["return_flag"].sum())
    return_rate_pct = float(df["return_flag"].mean() * 100.0)

    cust_orders = df.groupby("customer_key")["transaction_id"].nunique()
    repeat_custs = int((cust_orders > 1).sum())
    repeat_cust_keys = set(cust_orders[cust_orders > 1].index)
    repeat_sales = float(df.loc[df["customer_key"].isin(repeat_cust_keys), "sales"].sum())
    repeat_sales_pct = repeat_sales / total_sales * 100.0

    # Breakdowns
    yearly = (
        df.groupby("year", as_index=False)
        .agg(
            transactions=("transaction_id", "nunique"),
            quantity=("quantity", "sum"),
            sales=("sales", "sum"),
            profit=("profit", "sum"),
            returns=("return_flag", "sum"),
        )
        .sort_values("year")
    )
    yearly["margin_pct"] = yearly["profit"] / yearly["sales"] * 100.0

    monthly = (
        df.groupby(["year", "month_num", "month_name", "year_month"], as_index=False)
        .agg(
            transactions=("transaction_id", "nunique"),
            quantity=("quantity", "sum"),
            sales=("sales", "sum"),
            profit=("profit", "sum"),
        )
        .sort_values(["year", "month_num"])
    )
    monthly["margin_pct"] = monthly["profit"] / monthly["sales"] * 100.0

    regional = (
        df.groupby("region", as_index=False)
        .agg(
            transactions=("transaction_id", "nunique"),
            customers=("customer_key", "nunique"),
            quantity=("quantity", "sum"),
            sales=("sales", "sum"),
            profit=("profit", "sum"),
            avg_rating=("customer_rating", "mean"),
            return_rate=("return_flag", "mean"),
        )
        .sort_values("sales", ascending=False)
    )
    regional["margin_pct"] = regional["profit"] / regional["sales"] * 100.0
    regional["sales_share_pct"] = regional["sales"] / total_sales * 100.0
    regional["return_rate_pct"] = regional["return_rate"] * 100.0

    states = (
        df.groupby(["region", "state"], as_index=False)
        .agg(
            transactions=("transaction_id", "nunique"),
            sales=("sales", "sum"),
            profit=("profit", "sum"),
            avg_rating=("customer_rating", "mean"),
            return_rate=("return_flag", "mean"),
        )
        .sort_values("sales", ascending=False)
    )
    states["margin_pct"] = states["profit"] / states["sales"] * 100.0
    states["return_rate_pct"] = states["return_rate"] * 100.0

    categories = (
        df.groupby("product_category", as_index=False)
        .agg(
            transactions=("transaction_id", "nunique"),
            quantity=("quantity", "sum"),
            sales=("sales", "sum"),
            profit=("profit", "sum"),
            avg_discount=("discount", "mean"),
            avg_rating=("customer_rating", "mean"),
            return_rate=("return_flag", "mean"),
        )
        .sort_values("sales", ascending=False)
    )
    categories["margin_pct"] = categories["profit"] / categories["sales"] * 100.0
    categories["sales_share_pct"] = categories["sales"] / total_sales * 100.0
    categories["avg_discount_pct"] = categories["avg_discount"] * 100.0
    categories["return_rate_pct"] = categories["return_rate"] * 100.0

    products = (
        df.groupby(["product_key", "product_category", "product_name"], as_index=False)
        .agg(
            transactions=("transaction_id", "nunique"),
            quantity=("quantity", "sum"),
            sales=("sales", "sum"),
            profit=("profit", "sum"),
            avg_rating=("customer_rating", "mean"),
            return_rate=("return_flag", "mean"),
        )
        .sort_values("sales", ascending=False)
    )
    products["margin_pct"] = products["profit"] / products["sales"] * 100.0
    products["return_rate_pct"] = products["return_rate"] * 100.0

    segments = (
        df.groupby("customer_segment", as_index=False)
        .agg(
            transactions=("transaction_id", "nunique"),
            customers=("customer_key", "nunique"),
            sales=("sales", "sum"),
            profit=("profit", "sum"),
            avg_rating=("customer_rating", "mean"),
        )
        .sort_values("sales", ascending=False)
    )
    segments["margin_pct"] = segments["profit"] / segments["sales"] * 100.0
    segments["sales_share_pct"] = segments["sales"] / total_sales * 100.0

    payments = (
        df.groupby("payment_method", as_index=False)
        .agg(
            transactions=("transaction_id", "nunique"),
            sales=("sales", "sum"),
            profit=("profit", "sum"),
            avg_rating=("customer_rating", "mean"),
            return_rate=("return_flag", "mean"),
        )
        .sort_values("sales", ascending=False)
    )
    payments["margin_pct"] = payments["profit"] / payments["sales"] * 100.0
    payments["sales_share_pct"] = payments["sales"] / total_sales * 100.0
    payments["return_rate_pct"] = payments["return_rate"] * 100.0

    delivery = (
        df.groupby("delivery_mode", as_index=False)
        .agg(
            transactions=("transaction_id", "nunique"),
            sales=("sales", "sum"),
            profit=("profit", "sum"),
            avg_delivery_days=("delivery_days", "mean"),
            avg_rating=("customer_rating", "mean"),
            return_rate=("return_flag", "mean"),
        )
        .sort_values("sales", ascending=False)
    )
    delivery["margin_pct"] = delivery["profit"] / delivery["sales"] * 100.0
    delivery["return_rate_pct"] = delivery["return_rate"] * 100.0

    satisfaction = (
        df.groupby("satisfaction_level", as_index=False)
        .agg(
            transactions=("transaction_id", "nunique"),
            sales=("sales", "sum"),
            profit=("profit", "sum"),
            avg_rating=("customer_rating", "mean"),
            return_rate=("return_flag", "mean"),
        )
        .sort_values("avg_rating", ascending=False)
    )
    satisfaction["return_rate_pct"] = satisfaction["return_rate"] * 100.0

    discount_bands = (
        df.groupby("discount_band", as_index=False)
        .agg(
            transactions=("transaction_id", "nunique"),
            gross_sales=("gross_sales", "sum"),
            discount_amount=("discount_amount", "sum"),
            sales=("sales", "sum"),
            profit=("profit", "sum"),
        )
        .sort_values("discount_band")
    )
    discount_bands["margin_pct"] = discount_bands["profit"] / discount_bands["sales"] * 100.0

    print(
        f"KPIS | Txns={total_txns:,} | Custs={total_custs:,} (Repeat={repeat_custs:,}, "
        f"{repeat_sales_pct:.2f}% sales) | Qty={total_qty:,} | Sales={total_sales:,.2f} | "
        f"Profit={total_profit:,.2f} | Margin={margin_pct:.2f}% | AOV={aov:,.2f} | "
        f"AvgDisc={avg_disc_pct:.2f}% | Rating={avg_rating:.2f} | DelivDays={avg_deliv_days:.2f} | "
        f"Returns={returned_txns} ({return_rate_pct:.2f}%)"
    )

    # Write docs/business_insights.md
    lines = [
        "# Executive Business Insights Report (`retail_customer_sales_dataset.csv`)",
        "",
        f"**Dataset Scope:** Cleaned Retail Customer Sales Dataset (`{total_txns:,}` unique transactions, `{total_custs:,}` customers, `{total_prods}` products, `2023-01-01` to `2024-12-31`)",
        f"**Verified Totals:** `{total_sales:,.2f}` Sales | `{total_cost:,.2f}` Cost | `{total_profit:,.2f}` Profit (`{margin_pct:.2f}%` Margin) | `{total_qty:,}` Units | `{aov:,.2f}` AOV | `{return_rate_pct:.2f}%` Return Rate (`{returned_txns:,}` returns) | `{avg_rating:.2f}/5.0` Avg Rating",
        "",
        "> *Currency Note:* Monetary fields (`Sales`, `Cost`, `Profit`, `Unit_Price`, `Income`) are un-prefixed numbers in the raw CSV representing Indian retail transactions (`UPI`, Indian cities/states) and are presented consistently with `INR` / numeric scale throughout.",
        "",
        "## 1. Regional Performance",
        "",
        "| Region | Transactions | Customers | Sales | Sales Share | Profit | Margin % | Avg Rating | Return Rate |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for _, r in regional.iterrows():
        lines.append(
            f"| {r['region']} | {int(r['transactions']):,} | {int(r['customers']):,} | "
            f"{r['sales']:,.2f} | {r['sales_share_pct']:.2f}% | {r['profit']:,.2f} | "
            f"{r['margin_pct']:.2f}% | {r['avg_rating']:.2f} | {r['return_rate_pct']:.2f}% |"
        )

    lines.extend(
        [
            "",
            "## 2. Category & Top Product Performance",
            "",
            "| Category | Transactions | Quantity | Sales | Sales Share | Profit | Margin % | Return Rate |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for _, r in categories.iterrows():
        lines.append(
            f"| {r['product_category']} | {int(r['transactions']):,} | {int(r['quantity']):,} | "
            f"{r['sales']:,.2f} | {r['sales_share_pct']:.2f}% | {r['profit']:,.2f} | "
            f"{r['margin_pct']:.2f}% | {r['return_rate_pct']:.2f}% |"
        )

    lines.extend(
        [
            "",
            "### Top 10 Products by Sales",
            "",
            "| Rank | Product | Category | Transactions | Qty | Sales | Profit | Margin % |",
            "|---:|---|---|---:|---:|---:|---:|---:|",
        ]
    )
    for i, (_, r) in enumerate(products.head(10).iterrows(), start=1):
        lines.append(
            f"| {i} | {r['product_name']} | {r['product_category']} | {int(r['transactions']):,} | "
            f"{int(r['quantity']):,} | {r['sales']:,.2f} | {r['profit']:,.2f} | {r['margin_pct']:.2f}% |"
        )

    lines.extend(
        [
            "",
            "## 3. Payment Method, Delivery Mode & Satisfaction",
            "",
            "### Payment Method Mix",
            "",
            "| Payment Method | Transactions | Sales | Sales Share | Profit | Margin % | Return Rate |",
            "|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for _, r in payments.iterrows():
        lines.append(
            f"| {r['payment_method']} | {int(r['transactions']):,} | {r['sales']:,.2f} | "
            f"{r['sales_share_pct']:.2f}% | {r['profit']:,.2f} | {r['margin_pct']:.2f}% | {r['return_rate_pct']:.2f}% |"
        )

    lines.extend(
        [
            "",
            "### Delivery Mode & Satisfaction",
            "",
            "| Delivery Mode | Transactions | Sales | Profit | Avg Lead Days | Avg Rating | Return Rate |",
            "|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for _, r in delivery.iterrows():
        lines.append(
            f"| {r['delivery_mode']} | {int(r['transactions']):,} | {r['sales']:,.2f} | "
            f"{r['profit']:,.2f} | {r['avg_delivery_days']:.2f} | {r['avg_rating']:.2f} | {r['return_rate_pct']:.2f}% |"
        )

    lines.extend(
        [
            "",
            "### Customer Satisfaction & Return Behavior",
            "",
            "| Satisfaction Level | Transactions | Sales | Profit | Avg Rating | Return Rate |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for _, r in satisfaction.iterrows():
        lines.append(
            f"| {r['satisfaction_level']} | {int(r['transactions']):,} | {r['sales']:,.2f} | "
            f"{r['profit']:,.2f} | {r['avg_rating']:.2f} | {r['return_rate_pct']:.2f}% |"
        )

    lines.extend(
        [
            "",
            "## 4. Discount Band Impact",
            "",
            "| Discount Band | Transactions | Gross Sales | Discount Given | Net Sales | Net Profit | Margin % |",
            "|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for _, r in discount_bands.iterrows():
        lines.append(
            f"| {r['discount_band']} | {int(r['transactions']):,} | {r['gross_sales']:,.2f} | "
            f"{r['discount_amount']:,.2f} | {r['sales']:,.2f} | {r['profit']:,.2f} | {r['margin_pct']:.2f}% |"
        )

    BUSINESS_INSIGHTS_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")

    # Write docs/kpi_definitions.md
    kpi_lines = [
        "# KPI & DAX Measure Definitions",
        "",
        "| KPI / Measure | Definition | Exact Baseline Value |",
        "|---|---|---:|",
        f"| **Total Sales** | `SUM(FACT_SALES[sales])` | `{total_sales:,.2f}` |",
        f"| **Total Profit** | `SUM(FACT_SALES[profit])` | `{total_profit:,.2f}` |",
        f"| **Total Cost** | `SUM(FACT_SALES[cost])` | `{total_cost:,.2f}` |",
        f"| **Total Orders** | `DISTINCTCOUNT(FACT_SALES[transaction_id])` | `{total_txns:,}` |",
        f"| **Total Quantity** | `SUM(FACT_SALES[quantity])` | `{total_qty:,}` |",
        f"| **Average Order Value** | `DIVIDE([Total Sales], [Total Orders], 0)` | `{aov:,.2f}` |",
        f"| **Profit Margin %** | `DIVIDE([Total Profit], [Total Sales], 0)` | `{margin_pct:.2f}%` |",
        f"| **Total Customers** | `DISTINCTCOUNT(FACT_SALES[customer_key])` | `{total_custs:,}` |",
        f"| **Total Products** | `DISTINCTCOUNT(FACT_SALES[product_key])` | `{total_prods:,}` |",
        f"| **Average Discount** | `AVERAGE(FACT_SALES[discount])` | `{avg_disc_pct:.2f}%` |",
        f"| **Average Customer Rating** | `AVERAGE(FACT_SALES[customer_rating])` | `{avg_rating:.2f}` |",
        f"| **Avg Delivery Days** | `AVERAGE(FACT_SALES[delivery_days])` | `{avg_deliv_days:.2f}` |",
        f"| **Total Returns** | `SUM(FACT_SALES[return_flag])` | `{returned_txns:,}` |",
        f"| **Return Rate %** | `DIVIDE([Total Returns], [Total Orders], 0)` | `{return_rate_pct:.2f}%` |",
        f"| **Repeat Customers** | Distinct customers with `[Total Orders] > 1` | `{repeat_custs:,}` |",
        f"| **Repeat Customer Sales %** | Share of sales generated by repeat customers | `{repeat_sales_pct:.2f}%` |",
        "",
    ]
    KPI_DEFINITIONS_PATH.write_text("\n".join(kpi_lines), encoding="utf-8")

    return {
        "yearly": yearly,
        "monthly": monthly,
        "regional": regional,
        "states": states,
        "categories": categories,
        "products": products,
        "segments": segments,
        "payments": payments,
        "delivery": delivery,
        "satisfaction": satisfaction,
        "discount_bands": discount_bands,
    }


if __name__ == "__main__":
    compute_all_insights()
