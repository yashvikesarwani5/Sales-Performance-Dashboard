-- =============================================================================
-- Script: 06_advanced_analytics.sql
-- Purpose: Payment, Delivery SLA, Satisfaction, Returns & Discount Impact (Queries 23 - 28)
-- Target RDBMS: Oracle Database
-- =============================================================================

-- Query 23: Payment Method Revenue, Profitability, Rating & Return Rate
SELECT
    f.PAYMENT_METHOD,
    COUNT(DISTINCT f.TRANSACTION_ID)                            AS TOTAL_ORDERS,
    ROUND(SUM(f.SALES), 2)                                      AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)                                     AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2)   AS PROFIT_MARGIN_PCT,
    ROUND(
        (SUM(f.SALES) / NULLIF(SUM(SUM(f.SALES)) OVER (), 0)) * 100, 2
    )                                                           AS SALES_SHARE_PCT,
    ROUND(AVG(f.CUSTOMER_RATING), 2)                            AS AVG_RATING,
    ROUND(AVG(f.RETURN_FLAG) * 100, 2)                          AS RETURN_RATE_PCT
FROM FACT_SALES f
GROUP BY f.PAYMENT_METHOD
ORDER BY TOTAL_SALES DESC;

-- Query 24: Delivery Mode Lead-Time SLA and Return Analysis
SELECT
    f.DELIVERY_MODE,
    COUNT(DISTINCT f.TRANSACTION_ID)                            AS TOTAL_ORDERS,
    ROUND(AVG(f.DELIVERY_DAYS), 2)                              AS AVG_DELIVERY_DAYS,
    MIN(f.DELIVERY_DAYS)                                        AS MIN_DELIVERY_DAYS,
    MAX(f.DELIVERY_DAYS)                                        AS MAX_DELIVERY_DAYS,
    SUM(CASE WHEN f.DELIVERY_DAYS <= 3 THEN 1 ELSE 0 END)       AS FAST_DELIVERY_LE_3D,
    SUM(CASE WHEN f.DELIVERY_DAYS BETWEEN 4 AND 7 THEN 1 ELSE 0 END) AS STANDARD_4_7D,
    SUM(CASE WHEN f.DELIVERY_DAYS > 7 THEN 1 ELSE 0 END)        AS DELAYED_GT_7D,
    ROUND(SUM(f.SALES), 2)                                      AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)                                     AS TOTAL_PROFIT,
    ROUND(AVG(f.RETURN_FLAG) * 100, 2)                          AS RETURN_RATE_PCT
FROM FACT_SALES f
LEFT JOIN DIM_DATE od
    ON f.ORDER_DATE_KEY = od.DATE_KEY
GROUP BY f.DELIVERY_MODE
ORDER BY TOTAL_SALES DESC;

-- Query 25: Customer Satisfaction & Rating vs. Return Rate Analysis
SELECT
    f.SATISFACTION_LEVEL,
    COUNT(DISTINCT f.TRANSACTION_ID)                            AS TOTAL_ORDERS,
    ROUND(AVG(f.CUSTOMER_RATING), 2)                            AS AVG_CUSTOMER_RATING,
    ROUND(SUM(f.SALES), 2)                                      AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)                                     AS TOTAL_PROFIT,
    SUM(f.RETURN_FLAG)                                          AS RETURNED_ORDERS,
    ROUND(AVG(f.RETURN_FLAG) * 100, 2)                          AS RETURN_RATE_PCT
FROM FACT_SALES f
GROUP BY f.SATISFACTION_LEVEL
ORDER BY AVG_CUSTOMER_RATING DESC;

-- Query 26: Returns Analysis by Product Category and Returned Flag
SELECT
    p.PRODUCT_CATEGORY,
    f.RETURNED,
    COUNT(DISTINCT f.TRANSACTION_ID)                            AS TOTAL_ORDERS,
    SUM(f.QUANTITY)                                             AS TOTAL_QUANTITY,
    ROUND(SUM(f.SALES), 2)                                      AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)                                     AS TOTAL_PROFIT,
    ROUND(AVG(f.CUSTOMER_RATING), 2)                            AS AVG_RATING
FROM FACT_SALES f
INNER JOIN DIM_PRODUCT p
    ON f.PRODUCT_KEY = p.PRODUCT_KEY
GROUP BY p.PRODUCT_CATEGORY, f.RETURNED
ORDER BY p.PRODUCT_CATEGORY, f.RETURNED DESC;

-- Query 27: Discount Band vs. Profitability Impact Analysis
SELECT
    f.DISCOUNT_BAND,
    COUNT(DISTINCT f.TRANSACTION_ID)                            AS TOTAL_ORDERS,
    ROUND(AVG(f.DISCOUNT) * 100, 2)                             AS AVG_DISCOUNT_PCT,
    ROUND(SUM(f.GROSS_SALES), 2)                                AS GROSS_SALES,
    ROUND(SUM(f.DISCOUNT_AMOUNT), 2)                            AS DISCOUNT_GIVEN,
    ROUND(SUM(f.SALES), 2)                                      AS NET_SALES,
    ROUND(SUM(f.PROFIT), 2)                                     AS NET_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2)   AS PROFIT_MARGIN_PCT
FROM FACT_SALES f
GROUP BY f.DISCOUNT_BAND
ORDER BY f.DISCOUNT_BAND;

-- Query 28: Pareto (80/20) Product Revenue Concentration Using Window Functions
WITH PROD_SALES AS (
    SELECT
        p.PRODUCT_KEY,
        p.PRODUCT_CATEGORY,
        p.PRODUCT_NAME,
        SUM(f.SALES)    AS PRODUCT_SALES,
        SUM(f.PROFIT)   AS PRODUCT_PROFIT
    FROM FACT_SALES f
    INNER JOIN DIM_PRODUCT p
        ON f.PRODUCT_KEY = p.PRODUCT_KEY
    GROUP BY p.PRODUCT_KEY, p.PRODUCT_CATEGORY, p.PRODUCT_NAME
),
PARETO_CALC AS (
    SELECT
        PRODUCT_KEY,
        PRODUCT_CATEGORY,
        PRODUCT_NAME,
        PRODUCT_SALES,
        PRODUCT_PROFIT,
        ROW_NUMBER() OVER (ORDER BY PRODUCT_SALES DESC)         AS PROD_RANK,
        SUM(PRODUCT_SALES) OVER (
            ORDER BY PRODUCT_SALES DESC
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) / NULLIF(SUM(PRODUCT_SALES) OVER (), 0)               AS CUM_REVENUE_RATIO
    FROM PROD_SALES
)
SELECT
    PROD_RANK,
    PRODUCT_NAME,
    PRODUCT_CATEGORY,
    ROUND(PRODUCT_SALES, 2)                                     AS PRODUCT_SALES,
    ROUND(PRODUCT_PROFIT, 2)                                    AS PRODUCT_PROFIT,
    ROUND(CUM_REVENUE_RATIO * 100, 2)                           AS CUMULATIVE_REVENUE_PCT,
    CASE
        WHEN CUM_REVENUE_RATIO <= 0.80 THEN 'Class A (Top 80%)'
        WHEN CUM_REVENUE_RATIO <= 0.95 THEN 'Class B (Next 15%)'
        ELSE 'Class C (Tail 5%)'
    END AS ABC_CLASS
FROM PARETO_CALC
ORDER BY PROD_RANK;
