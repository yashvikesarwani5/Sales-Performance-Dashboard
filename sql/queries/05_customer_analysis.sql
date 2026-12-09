-- =============================================================================
-- Script: 05_customer_analysis.sql
-- Purpose: Customer Ranking, Segment Breakdown, and Loyalty Queries (Queries 18, 23 - 24)
-- Target RDBMS: Oracle Database
-- =============================================================================

-- Query 18: Customer-Wise Sales Ranking (Top 25 Customers with ROW_NUMBER, RANK, DENSE_RANK)
WITH CUSTOMER_REV AS (
    SELECT
        c.CUSTOMER_KEY,
        c.CUSTOMER_ID,
        c.CUSTOMER_NAME,
        c.SEGMENT,
        COUNT(DISTINCT f.ORDER_ID)  AS TOTAL_ORDERS,
        SUM(f.QUANTITY)             AS TOTAL_UNITS,
        SUM(f.SALES)                AS TOTAL_SALES,
        SUM(f.PROFIT)               AS TOTAL_PROFIT,
        ROW_NUMBER() OVER (ORDER BY SUM(f.SALES) DESC) AS SALES_ROW_NUM,
        RANK()       OVER (ORDER BY SUM(f.SALES) DESC) AS SALES_RANK,
        DENSE_RANK() OVER (ORDER BY SUM(f.SALES) DESC) AS SALES_DENSE_RANK
    FROM FACT_SALES f
    INNER JOIN DIM_CUSTOMER c
        ON f.CUSTOMER_KEY = c.CUSTOMER_KEY
    GROUP BY
        c.CUSTOMER_KEY,
        c.CUSTOMER_ID,
        c.CUSTOMER_NAME,
        c.SEGMENT
)
SELECT
    SALES_ROW_NUM,
    SALES_RANK,
    SALES_DENSE_RANK,
    CUSTOMER_ID,
    CUSTOMER_NAME,
    SEGMENT,
    TOTAL_ORDERS,
    TOTAL_UNITS,
    ROUND(TOTAL_SALES, 2)                                   AS TOTAL_SALES,
    ROUND(TOTAL_PROFIT, 2)                                  AS TOTAL_PROFIT,
    ROUND((TOTAL_PROFIT / NULLIF(TOTAL_SALES, 0)) * 100, 2) AS PROFIT_MARGIN_PCT
FROM CUSTOMER_REV
WHERE SALES_ROW_NUM <= 25
ORDER BY SALES_ROW_NUM;

-- Query 23: Customer Segment Performance and Contribution
SELECT
    c.SEGMENT,
    COUNT(DISTINCT c.CUSTOMER_KEY)                                  AS CUSTOMER_COUNT,
    COUNT(DISTINCT f.ORDER_ID)                                      AS TOTAL_ORDERS,
    ROUND(SUM(f.SALES), 2)                                          AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)                                         AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2)       AS PROFIT_MARGIN_PCT,
    ROUND(SUM(f.SALES) / NULLIF(COUNT(DISTINCT c.CUSTOMER_KEY), 0), 2) AS REVENUE_PER_CUSTOMER,
    ROUND(
        (SUM(f.SALES) / NULLIF(SUM(SUM(f.SALES)) OVER (), 0)) * 100, 2
    )                                                               AS SEGMENT_SALES_SHARE_PCT
FROM FACT_SALES f
INNER JOIN DIM_CUSTOMER c
    ON f.CUSTOMER_KEY = c.CUSTOMER_KEY
GROUP BY c.SEGMENT
ORDER BY TOTAL_SALES DESC;

-- Query 24: High-Value Repeat Customers Above Average Customer Spend (Subquery + HAVING)
SELECT
    c.CUSTOMER_ID,
    c.CUSTOMER_NAME,
    c.SEGMENT,
    COUNT(DISTINCT f.ORDER_ID)  AS ORDER_COUNT,
    ROUND(SUM(f.SALES), 2)      AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)     AS TOTAL_PROFIT,
    CASE
        WHEN COUNT(DISTINCT f.ORDER_ID) >= 10 THEN 'VIP Loyal (>=10 Orders)'
        ELSE 'Repeat High-Value (5-9 Orders)'
    END                         AS LOYALTY_TIER
FROM FACT_SALES f
INNER JOIN DIM_CUSTOMER c
    ON f.CUSTOMER_KEY = c.CUSTOMER_KEY
GROUP BY
    c.CUSTOMER_KEY,
    c.CUSTOMER_ID,
    c.CUSTOMER_NAME,
    c.SEGMENT
HAVING
    COUNT(DISTINCT f.ORDER_ID) >= 5
    AND SUM(f.SALES) > (
        SELECT AVG(CUST_SALES)
        FROM (
            SELECT SUM(f2.SALES) AS CUST_SALES
            FROM FACT_SALES f2
            GROUP BY f2.CUSTOMER_KEY
        )
    )
ORDER BY TOTAL_SALES DESC;
