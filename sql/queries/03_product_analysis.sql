-- =============================================================================
-- Script: 03_product_analysis.sql
-- Purpose: Category and Product Revenue, Profit, Rating & Return Analysis (Queries 11 - 14)
-- Target RDBMS: Oracle Database
-- =============================================================================

-- Query 11: Sales, Profit, Rating & Returns by Product Category
SELECT
    p.PRODUCT_CATEGORY,
    COUNT(DISTINCT f.TRANSACTION_ID)                            AS TOTAL_ORDERS,
    SUM(f.QUANTITY)                                             AS TOTAL_QUANTITY,
    ROUND(SUM(f.SALES), 2)                                      AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)                                     AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2)   AS PROFIT_MARGIN_PCT,
    ROUND(AVG(f.CUSTOMER_RATING), 2)                            AS AVG_RATING,
    ROUND(AVG(f.RETURN_FLAG) * 100, 2)                          AS RETURN_RATE_PCT,
    ROUND(
        (SUM(f.SALES) / NULLIF(SUM(SUM(f.SALES)) OVER (), 0)) * 100, 2
    )                                                           AS SALES_SHARE_PCT
FROM FACT_SALES f
INNER JOIN DIM_PRODUCT p
    ON f.PRODUCT_KEY = p.PRODUCT_KEY
GROUP BY p.PRODUCT_CATEGORY
ORDER BY TOTAL_SALES DESC;

-- Query 12: Top 10 Products by Revenue
WITH PROD_RANK AS (
    SELECT
        p.PRODUCT_KEY,
        p.PRODUCT_CATEGORY,
        p.PRODUCT_NAME,
        COUNT(DISTINCT f.TRANSACTION_ID)                        AS TOTAL_ORDERS,
        SUM(f.QUANTITY)                                         AS TOTAL_QUANTITY,
        ROUND(SUM(f.SALES), 2)                                  AS TOTAL_SALES,
        ROUND(SUM(f.PROFIT), 2)                                 AS TOTAL_PROFIT,
        ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2) AS PROFIT_MARGIN_PCT,
        ROW_NUMBER() OVER (ORDER BY SUM(f.SALES) DESC)          AS SALES_RANK
    FROM FACT_SALES f
    INNER JOIN DIM_PRODUCT p
        ON f.PRODUCT_KEY = p.PRODUCT_KEY
    GROUP BY p.PRODUCT_KEY, p.PRODUCT_CATEGORY, p.PRODUCT_NAME
)
SELECT *
FROM PROD_RANK
WHERE SALES_RANK <= 10
ORDER BY SALES_RANK;

-- Query 13: Top 10 Products by Profit
WITH PROD_PROFIT_RANK AS (
    SELECT
        p.PRODUCT_KEY,
        p.PRODUCT_CATEGORY,
        p.PRODUCT_NAME,
        ROUND(SUM(f.SALES), 2)                                  AS TOTAL_SALES,
        ROUND(SUM(f.PROFIT), 2)                                 AS TOTAL_PROFIT,
        ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2) AS PROFIT_MARGIN_PCT,
        DENSE_RANK() OVER (ORDER BY SUM(f.PROFIT) DESC)         AS PROFIT_RANK
    FROM FACT_SALES f
    INNER JOIN DIM_PRODUCT p
        ON f.PRODUCT_KEY = p.PRODUCT_KEY
    GROUP BY p.PRODUCT_KEY, p.PRODUCT_CATEGORY, p.PRODUCT_NAME
)
SELECT *
FROM PROD_PROFIT_RANK
WHERE PROFIT_RANK <= 10
ORDER BY PROFIT_RANK;

-- Query 14: Bottom 10 Products by Revenue and Return Rates Across All 25 Products
SELECT
    p.PRODUCT_CATEGORY,
    p.PRODUCT_NAME,
    COUNT(DISTINCT f.TRANSACTION_ID)                            AS TOTAL_ORDERS,
    ROUND(SUM(f.SALES), 2)                                      AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)                                     AS TOTAL_PROFIT,
    ROUND(AVG(f.CUSTOMER_RATING), 2)                            AS AVG_RATING,
    SUM(f.RETURN_FLAG)                                          AS RETURN_COUNT,
    ROUND(AVG(f.RETURN_FLAG) * 100, 2)                          AS RETURN_RATE_PCT,
    RANK() OVER (ORDER BY SUM(f.SALES) ASC)                     AS LOW_SALES_RANK
FROM FACT_SALES f
INNER JOIN DIM_PRODUCT p
    ON f.PRODUCT_KEY = p.PRODUCT_KEY
GROUP BY p.PRODUCT_CATEGORY, p.PRODUCT_NAME
ORDER BY TOTAL_SALES ASC;
