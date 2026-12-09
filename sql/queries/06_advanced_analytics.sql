-- =============================================================================
-- Script: 06_advanced_analytics.sql
-- Purpose: Shipping Performance, Discount Impact, and Pareto Analysis (Queries 21 - 22, 25)
-- Target RDBMS: Oracle Database
-- =============================================================================

-- Query 21: Shipping Time Analysis by Ship Mode and Fulfillment SLA Buckets
SELECT
    f.SHIP_MODE,
    COUNT(DISTINCT f.ORDER_ID)                                  AS TOTAL_ORDERS,
    COUNT(*)                                                    AS LINE_ITEMS,
    ROUND(AVG(f.SHIPPING_DAYS), 2)                              AS AVG_SHIPPING_DAYS,
    MIN(f.SHIPPING_DAYS)                                        AS MIN_SHIPPING_DAYS,
    MAX(f.SHIPPING_DAYS)                                        AS MAX_SHIPPING_DAYS,
    SUM(CASE WHEN f.SHIPPING_DAYS <= 2 THEN 1 ELSE 0 END)       AS FAST_SHIP_LINES_LE_2D,
    SUM(CASE WHEN f.SHIPPING_DAYS BETWEEN 3 AND 5 THEN 1 ELSE 0 END) AS STANDARD_LINES_3_5D,
    SUM(CASE WHEN f.SHIPPING_DAYS > 5 THEN 1 ELSE 0 END)        AS DELAYED_LINES_GT_5D,
    ROUND(SUM(f.SALES), 2)                                      AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)                                     AS TOTAL_PROFIT
FROM FACT_SALES f
LEFT JOIN DIM_DATE od
    ON f.ORDER_DATE_KEY = od.DATE_KEY
GROUP BY f.SHIP_MODE
ORDER BY AVG_SHIPPING_DAYS ASC;

-- Query 22: Discount vs. Profitability Impact Analysis
WITH DISCOUNT_BANDS AS (
    SELECT
        f.SALES_LINE_KEY,
        f.SALES,
        f.GROSS_SALES,
        f.DISCOUNT_AMOUNT,
        f.PROFIT,
        f.DISCOUNT,
        CASE
            WHEN f.DISCOUNT = 0                        THEN '1. No Discount (0%)'
            WHEN f.DISCOUNT > 0 AND f.DISCOUNT <= 0.10 THEN '2. Low Discount (1-10%)'
            WHEN f.DISCOUNT > 0.10 AND f.DISCOUNT <= 0.20 THEN '3. Medium Discount (11-20%)'
            WHEN f.DISCOUNT > 0.20 AND f.DISCOUNT <= 0.40 THEN '4. High Discount (21-40%)'
            ELSE '5. Deep Discount (>40%)'
        END AS DISCOUNT_BAND
    FROM FACT_SALES f
)
SELECT
    DISCOUNT_BAND,
    COUNT(*)                                                    AS LINE_ITEMS,
    ROUND(AVG(DISCOUNT) * 100, 1)                               AS AVG_DISCOUNT_PCT,
    ROUND(SUM(GROSS_SALES), 2)                                  AS GROSS_SALES,
    ROUND(SUM(DISCOUNT_AMOUNT), 2)                              AS DISCOUNT_GIVEN,
    ROUND(SUM(SALES), 2)                                        AS NET_SALES,
    ROUND(SUM(PROFIT), 2)                                       AS NET_PROFIT,
    ROUND((SUM(PROFIT) / NULLIF(SUM(SALES), 0)) * 100, 2)       AS PROFIT_MARGIN_PCT,
    SUM(CASE WHEN PROFIT < 0 THEN 1 ELSE 0 END)                 AS LOSS_LINES,
    ROUND((SUM(CASE WHEN PROFIT < 0 THEN 1 ELSE 0 END) / COUNT(*)) * 100, 1) AS LOSS_RATE_PCT
FROM DISCOUNT_BANDS
GROUP BY DISCOUNT_BAND
ORDER BY DISCOUNT_BAND;

-- Query 25: Pareto (80/20) Product Revenue Concentration Using Window Functions
WITH PROD_SALES AS (
    SELECT
        p.PRODUCT_KEY,
        p.PRODUCT_ID,
        p.PRODUCT_NAME,
        p.CATEGORY,
        SUM(f.SALES)  AS PRODUCT_SALES,
        SUM(f.PROFIT) AS PRODUCT_PROFIT
    FROM FACT_SALES f
    INNER JOIN DIM_PRODUCT p
        ON f.PRODUCT_KEY = p.PRODUCT_KEY
    GROUP BY
        p.PRODUCT_KEY,
        p.PRODUCT_ID,
        p.PRODUCT_NAME,
        p.CATEGORY
),
PARETO_CALC AS (
    SELECT
        PRODUCT_KEY,
        PRODUCT_ID,
        PRODUCT_NAME,
        CATEGORY,
        PRODUCT_SALES,
        PRODUCT_PROFIT,
        ROW_NUMBER() OVER (ORDER BY PRODUCT_SALES DESC) AS PROD_RANK,
        SUM(PRODUCT_SALES) OVER (
            ORDER BY PRODUCT_SALES DESC
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) / NULLIF(SUM(PRODUCT_SALES) OVER (), 0)       AS CUM_REVENUE_RATIO
    FROM PROD_SALES
)
SELECT
    CASE
        WHEN CUM_REVENUE_RATIO <= 0.80 THEN 'Class A (Top 80% Revenue)'
        WHEN CUM_REVENUE_RATIO <= 0.95 THEN 'Class B (Next 15% Revenue)'
        ELSE 'Class C (Bottom 5% Revenue)'
    END                                                 AS PARETO_CLASS,
    COUNT(*)                                            AS PRODUCT_COUNT,
    ROUND((COUNT(*) / SUM(COUNT(*)) OVER ()) * 100, 2)  AS PCT_OF_PRODUCTS,
    ROUND(SUM(PRODUCT_SALES), 2)                        AS CLASS_SALES,
    ROUND(SUM(PRODUCT_PROFIT), 2)                       AS CLASS_PROFIT
FROM PARETO_CALC
GROUP BY
    CASE
        WHEN CUM_REVENUE_RATIO <= 0.80 THEN 'Class A (Top 80% Revenue)'
        WHEN CUM_REVENUE_RATIO <= 0.95 THEN 'Class B (Next 15% Revenue)'
        ELSE 'Class C (Bottom 5% Revenue)'
    END
ORDER BY PARETO_CLASS;
