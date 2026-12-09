-- =============================================================================
-- Script: 03_product_analysis.sql
-- Purpose: Product, Category, and Sub-Category Analysis (Queries 11 - 13, 16 - 17)
-- Target RDBMS: Oracle Database
-- =============================================================================

-- Query 11: Top 10 Products by Revenue (Using ROW_NUMBER() and CTE)
WITH PRODUCT_REV AS (
    SELECT
        p.PRODUCT_KEY,
        p.PRODUCT_ID,
        p.PRODUCT_NAME,
        p.CATEGORY,
        p.SUB_CATEGORY,
        SUM(f.QUANTITY) AS UNITS_SOLD,
        SUM(f.SALES)    AS TOTAL_SALES,
        SUM(f.PROFIT)   AS TOTAL_PROFIT,
        ROW_NUMBER() OVER (ORDER BY SUM(f.SALES) DESC) AS REV_RN
    FROM FACT_SALES f
    INNER JOIN DIM_PRODUCT p
        ON f.PRODUCT_KEY = p.PRODUCT_KEY
    GROUP BY
        p.PRODUCT_KEY,
        p.PRODUCT_ID,
        p.PRODUCT_NAME,
        p.CATEGORY,
        p.SUB_CATEGORY
)
SELECT
    REV_RN                                                      AS REVENUE_RANK,
    PRODUCT_ID,
    PRODUCT_NAME,
    CATEGORY,
    SUB_CATEGORY,
    UNITS_SOLD,
    ROUND(TOTAL_SALES, 2)                                       AS TOTAL_SALES,
    ROUND(TOTAL_PROFIT, 2)                                      AS TOTAL_PROFIT,
    ROUND((TOTAL_PROFIT / NULLIF(TOTAL_SALES, 0)) * 100, 2)     AS PROFIT_MARGIN_PCT
FROM PRODUCT_REV
WHERE REV_RN <= 10
ORDER BY REV_RN;

-- Query 12: Top 10 Products by Net Profit (Using RANK() and DENSE_RANK())
WITH PRODUCT_PROF AS (
    SELECT
        p.PRODUCT_KEY,
        p.PRODUCT_ID,
        p.PRODUCT_NAME,
        p.CATEGORY,
        p.SUB_CATEGORY,
        SUM(f.SALES)    AS TOTAL_SALES,
        SUM(f.PROFIT)   AS TOTAL_PROFIT,
        SUM(f.QUANTITY) AS UNITS_SOLD,
        RANK()       OVER (ORDER BY SUM(f.PROFIT) DESC) AS PROFIT_RANK,
        DENSE_RANK() OVER (ORDER BY SUM(f.PROFIT) DESC) AS PROFIT_DENSE_RANK
    FROM FACT_SALES f
    INNER JOIN DIM_PRODUCT p
        ON f.PRODUCT_KEY = p.PRODUCT_KEY
    GROUP BY
        p.PRODUCT_KEY,
        p.PRODUCT_ID,
        p.PRODUCT_NAME,
        p.CATEGORY,
        p.SUB_CATEGORY
)
SELECT
    PROFIT_RANK,
    PROFIT_DENSE_RANK,
    PRODUCT_ID,
    PRODUCT_NAME,
    CATEGORY,
    SUB_CATEGORY,
    UNITS_SOLD,
    ROUND(TOTAL_SALES, 2)                                       AS TOTAL_SALES,
    ROUND(TOTAL_PROFIT, 2)                                      AS TOTAL_PROFIT,
    ROUND((TOTAL_PROFIT / NULLIF(TOTAL_SALES, 0)) * 100, 2)     AS PROFIT_MARGIN_PCT
FROM PRODUCT_PROF
WHERE PROFIT_RANK <= 10
ORDER BY PROFIT_RANK;

-- Query 13: Bottom 10 Loss-Making Products (GROUP BY + HAVING SUM(PROFIT) < 0)
SELECT
    LOSS_RANK,
    PRODUCT_ID,
    PRODUCT_NAME,
    CATEGORY,
    SUB_CATEGORY,
    ORDER_LINES,
    AVG_DISCOUNT_PCT,
    TOTAL_SALES,
    TOTAL_PROFIT
FROM (
    SELECT
        p.PRODUCT_ID,
        p.PRODUCT_NAME,
        p.CATEGORY,
        p.SUB_CATEGORY,
        COUNT(*)                                                    AS ORDER_LINES,
        ROUND(AVG(f.DISCOUNT) * 100, 1)                             AS AVG_DISCOUNT_PCT,
        ROUND(SUM(f.SALES), 2)                                      AS TOTAL_SALES,
        ROUND(SUM(f.PROFIT), 2)                                     AS TOTAL_PROFIT,
        ROW_NUMBER() OVER (ORDER BY SUM(f.PROFIT) ASC)              AS LOSS_RANK
    FROM FACT_SALES f
    INNER JOIN DIM_PRODUCT p
        ON f.PRODUCT_KEY = p.PRODUCT_KEY
    GROUP BY
        p.PRODUCT_KEY,
        p.PRODUCT_ID,
        p.PRODUCT_NAME,
        p.CATEGORY,
        p.SUB_CATEGORY
    HAVING SUM(f.PROFIT) < 0
)
WHERE LOSS_RANK <= 10
ORDER BY LOSS_RANK;

-- Query 16: Sales and Profitability by Product Category
SELECT
    p.CATEGORY,
    COUNT(DISTINCT f.ORDER_ID)                                  AS TOTAL_ORDERS,
    COUNT(*)                                                    AS LINE_ITEMS,
    SUM(f.QUANTITY)                                             AS TOTAL_QUANTITY,
    ROUND(SUM(f.SALES), 4)                                      AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 4)                                     AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2)   AS PROFIT_MARGIN_PCT,
    ROUND(
        (SUM(f.SALES) / NULLIF(SUM(SUM(f.SALES)) OVER (), 0)) * 100, 2
    )                                                           AS SALES_SHARE_PCT
FROM FACT_SALES f
INNER JOIN DIM_PRODUCT p
    ON f.PRODUCT_KEY = p.PRODUCT_KEY
GROUP BY p.CATEGORY
ORDER BY TOTAL_SALES DESC;

-- Query 17: Sales and Profitability by Sub-Category (With Category Rank)
SELECT
    p.CATEGORY,
    p.SUB_CATEGORY,
    COUNT(*)                                                    AS LINE_ITEMS,
    SUM(f.QUANTITY)                                             AS TOTAL_QUANTITY,
    ROUND(SUM(f.SALES), 2)                                      AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)                                     AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2)   AS PROFIT_MARGIN_PCT,
    CASE
        WHEN SUM(f.PROFIT) < 0 THEN 'Loss-Making'
        WHEN (SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) >= 0.15 THEN 'High Margin (>=15%)'
        ELSE 'Moderate Margin'
    END                                                         AS MARGIN_TIER,
    RANK() OVER (
        PARTITION BY p.CATEGORY
        ORDER BY SUM(f.SALES) DESC
    )                                                           AS RANK_IN_CATEGORY
FROM FACT_SALES f
INNER JOIN DIM_PRODUCT p
    ON f.PRODUCT_KEY = p.PRODUCT_KEY
GROUP BY
    p.CATEGORY,
    p.SUB_CATEGORY
ORDER BY TOTAL_SALES DESC;
