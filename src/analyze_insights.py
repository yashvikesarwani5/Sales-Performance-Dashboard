"""Compute exact business insights from processed star-schema CSVs."""

from __future__ import annotations

import pandas as pd

from src.config import (
    DIM_CUSTOMER_PATH,
    DIM_DATE_PATH,
    DIM_GEOGRAPHY_PATH,
    DIM_PRODUCT_PATH,
    FACT_SALES_PATH,
)


def compute_all_insights() -> None:
    fact = pd.read_csv(FACT_SALES_PATH)
    cust = pd.read_csv(DIM_CUSTOMER_PATH)
    prod = pd.read_csv(DIM_PRODUCT_PATH)
    geo = pd.read_csv(DIM_GEOGRAPHY_PATH, dtype={"postal_code": str})
    dt = pd.read_csv(DIM_DATE_PATH)

    df = (
        fact.merge(cust, on="customer_key")
        .merge(prod, on="product_key")
        .merge(geo, on="geography_key")
        .merge(dt, left_on="order_date_key", right_on="date_key")
    )

    total_sales = float(df["sales"].sum())
    total_profit = float(df["profit"].sum())
    total_orders = int(df["order_id"].nunique())
    total_qty = int(df["quantity"].sum())

    print(
        f"TOTALS: rows={len(df)}, orders={total_orders}, qty={total_qty}, "
        f"sales={total_sales:.4f}, profit={total_profit:.4f}, "
        f"margin={total_profit / total_sales * 100:.2f}%, "
        f"aov={total_sales / total_orders:.2f}, avg_disc={df['discount'].mean() * 100:.2f}%"
    )

    print("\n--- REGION ---")
    reg = (
        df.groupby("region")
        .agg(orders=("order_id", "nunique"), sales=("sales", "sum"), profit=("profit", "sum"))
        .sort_values("sales", ascending=False)
    )
    reg["margin_pct"] = reg["profit"] / reg["sales"] * 100
    reg["sales_share_pct"] = reg["sales"] / total_sales * 100
    reg["profit_share_pct"] = reg["profit"] / total_profit * 100
    print(reg.round(2).to_string())

    print("\n--- CATEGORY ---")
    cat = (
        df.groupby("category")
        .agg(
            orders=("order_id", "nunique"),
            qty=("quantity", "sum"),
            sales=("sales", "sum"),
            profit=("profit", "sum"),
        )
        .sort_values("sales", ascending=False)
    )
    cat["margin_pct"] = cat["profit"] / cat["sales"] * 100
    cat["sales_share_pct"] = cat["sales"] / total_sales * 100
    print(cat.round(2).to_string())

    print("\n--- SUB-CATEGORY ---")
    sub = (
        df.groupby(["category", "sub_category"])
        .agg(sales=("sales", "sum"), profit=("profit", "sum"), avg_disc=("discount", "mean"))
        .sort_values("profit", ascending=False)
    )
    sub["margin_pct"] = sub["profit"] / sub["sales"] * 100
    sub["avg_disc"] = sub["avg_disc"] * 100
    print(sub.round(2).to_string())

    print("\n--- TOP 10 PRODUCTS BY SALES ---")
    p_sales = (
        df.groupby(["product_key", "product_id", "product_name", "category", "sub_category"])
        .agg(units=("quantity", "sum"), sales=("sales", "sum"), profit=("profit", "sum"))
        .sort_values("sales", ascending=False)
        .head(10)
    )
    p_sales["margin_pct"] = p_sales["profit"] / p_sales["sales"] * 100
    print(p_sales.round(2).to_string())

    print("\n--- TOP 10 PRODUCTS BY PROFIT ---")
    p_prof = (
        df.groupby(["product_key", "product_id", "product_name", "category", "sub_category"])
        .agg(units=("quantity", "sum"), sales=("sales", "sum"), profit=("profit", "sum"))
        .sort_values("profit", ascending=False)
        .head(10)
    )
    p_prof["margin_pct"] = p_prof["profit"] / p_prof["sales"] * 100
    print(p_prof.round(2).to_string())

    print("\n--- BOTTOM 10 LOSS-MAKING PRODUCTS ---")
    p_loss = df.groupby(["product_key", "product_id", "product_name", "category", "sub_category"]).agg(
        lines=("sales_line_key", "count"),
        avg_disc=("discount", "mean"),
        sales=("sales", "sum"),
        profit=("profit", "sum"),
    )
    p_loss = p_loss[p_loss["profit"] < 0].sort_values("profit", ascending=True).head(10)
    p_loss["avg_disc"] = p_loss["avg_disc"] * 100
    print(p_loss.round(2).to_string())

    print("\n--- YEARLY TRENDS ---")
    yr = df.groupby("year").agg(orders=("order_id", "nunique"), sales=("sales", "sum"), profit=("profit", "sum")).sort_index()
    yr["margin_pct"] = yr["profit"] / yr["sales"] * 100
    yr["yoy_sales_pct"] = yr["sales"].pct_change() * 100
    yr["yoy_profit_pct"] = yr["profit"].pct_change() * 100
    print(yr.round(2).to_string())

    print("\n--- CALENDAR MONTH SEASONALITY (AGGREGATED ACROSS 2014-2017) ---")
    mo = df.groupby("month_num").agg(month_name=("month_name", "first"), sales=("sales", "sum"), profit=("profit", "sum")).sort_index()
    mo["margin_pct"] = mo["profit"] / mo["sales"] * 100
    print(mo.round(2).to_string())

    print("\n--- TOP 5 YEAR-MONTHS ---")
    ym = df.groupby("year_month").agg(sales=("sales", "sum"), profit=("profit", "sum")).sort_values("sales", ascending=False).head(5)
    print(ym.round(2).to_string())

    print("\n--- DISCOUNT BANDS ---")
    def band(d: float) -> str:
        if d == 0:
            return "1. 0%"
        if d <= 0.10:
            return "2. 1-10%"
        if d <= 0.20:
            return "3. 11-20%"
        if d <= 0.40:
            return "4. 21-40%"
        return "5. >40%"

    df["disc_band"] = df["discount"].apply(band)
    db = df.groupby("disc_band").agg(
        lines=("sales_line_key", "count"),
        sales=("sales", "sum"),
        profit=("profit", "sum"),
        loss_lines=("profit", lambda s: int((s < 0).sum())),
    )
    db["margin_pct"] = db["profit"] / db["sales"] * 100
    db["loss_rate_pct"] = db["loss_lines"] / db["lines"] * 100
    print(db.round(2).to_string())

    print("\n--- SEGMENT & REPEAT CUSTOMERS ---")
    seg = (
        df.groupby("segment")
        .agg(custs=("customer_key", "nunique"), orders=("order_id", "nunique"), sales=("sales", "sum"), profit=("profit", "sum"))
        .sort_values("sales", ascending=False)
    )
    seg["margin_pct"] = seg["profit"] / seg["sales"] * 100
    seg["sales_share_pct"] = seg["sales"] / total_sales * 100
    print(seg.round(2).to_string())

    cust_ord = df.groupby("customer_key").agg(orders=("order_id", "nunique"), sales=("sales", "sum"), profit=("profit", "sum"))
    rep = cust_ord[cust_ord["orders"] > 1]
    print(
        f"Total customers={len(cust_ord)}, Repeat (>1 order)={len(rep)} "
        f"({len(rep) / len(cust_ord) * 100:.2f}%), Repeat sales={rep['sales'].sum():.2f} "
        f"({rep['sales'].sum() / total_sales * 100:.2f}%)"
    )

    print("\n--- TOP 5 STATES & BOTTOM 5 STATES BY PROFIT ---")
    st = df.groupby(["region", "state"]).agg(sales=("sales", "sum"), profit=("profit", "sum")).sort_values("sales", ascending=False)
    st["margin_pct"] = st["profit"] / st["sales"] * 100
    print(st.head(5).round(2).to_string())
    print("\nBottom 5 states by profit:")
    print(st.sort_values("profit").head(5).round(2).to_string())

    print("\n--- SHIP MODE ---")
    sm = (
        df.groupby("ship_mode")
        .agg(orders=("order_id", "nunique"), avg_days=("shipping_days", "mean"), sales=("sales", "sum"), profit=("profit", "sum"))
        .sort_values("sales", ascending=False)
    )
    sm["margin_pct"] = sm["profit"] / sm["sales"] * 100
    print(sm.round(2).to_string())


if __name__ == "__main__":
    compute_all_insights()
