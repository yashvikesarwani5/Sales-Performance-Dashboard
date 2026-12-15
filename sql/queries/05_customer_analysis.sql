-- =============================================================================
-- Script: 05_customer_analysis.sql
-- Purpose: Customer Ranking, Segments, Demographics & Repeat Buyers (Queries 19 - 22)
-- Target RDBMS: Oracle Database
-- =============================================================================

-- Query 19: Customer Sales Ranking (Top 25 Customers)
WITH CUST_RANK AS (
    SELECT
        c.CUSTOMER_KEY,
        c.CUSTOMER_ID,
        c.GENDER,
        c.AGE,
        c.AGE_GROUP,
        c.INCOME,
        c.INCOME_BRACKET,
        COUNT(DISTINCT f.TRANSACTION_ID)                        AS TOTAL_ORDERS,
        SUM(f.QUANTITY)                                         AS TOTAL_QUANTITY,
        ROUND(SUM(f.SALES), 2)                                  AS TOTAL_SALES,
        ROUND(SUM(f.PROFIT), 2)                                 AS TOTAL_PROFIT,
        ROUND(AVG(f.CUSTOMER_RATING), 2)                        AS AVG_RATING,
        RANK() OVER (ORDER BY SUM(f.SALES) DESC)                AS SALES_RANK
    FROM FACT_SALES f
    INNER JOIN DIM_CUSTOMER c
        ON f.CUSTOMER_KEY = c.CUSTOMER_KEY
    GROUP BY
        c.CUSTOMER_KEY, c.CUSTOMER_ID, c.GENDER, c.AGE,
        c.AGE_GROUP, c.INCOME, c.INCOME_BRACKET
)
SELECT *
FROM CUST_RANK
WHERE SALES_RANK <= 25
ORDER BY SALES_RANK;

-- Query 20: Customer Segment Performance
SELECT
    f.CUSTOMER_SEGMENT,
    COUNT(DISTINCT f.TRANSACTION_ID)                            AS TOTAL_ORDERS,
    COUNT(DISTINCT f.CUSTOMER_KEY)                              AS ACTIVE_CUSTOMERS,
    ROUND(SUM(f.SALES), 2)                                      AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)                                     AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2)   AS PROFIT_MARGIN_PCT,
    ROUND(
        (SUM(f.SALES) / NULLIF(SUM(SUM(f.SALES)) OVER (), 0)) * 100, 2
    )                                                           AS SALES_SHARE_PCT,
    ROUND(AVG(f.CUSTOMER_RATING), 2)                            AS AVG_RATING,
    ROUND(AVG(f.RETURN_FLAG) * 100, 2)                          AS RETURN_RATE_PCT
FROM FACT_SALES f
GROUP BY f.CUSTOMER_SEGMENT
ORDER BY TOTAL_SALES DESC;

-- Query 21: Demographic Performance by Age Group and Gender
SELECT
    c.AGE_GROUP,
    c.GENDER,
    COUNT(DISTINCT c.CUSTOMER_KEY)                              AS UNIQUE_CUSTOMERS,
    COUNT(DISTINCT f.TRANSACTION_ID)                            AS TOTAL_ORDERS,
    ROUND(SUM(f.SALES), 2)                                      AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)                                     AS TOTAL_PROFIT,
    ROUND(AVG(f.CUSTOMER_RATING), 2)                            AS AVG_RATING
FROM FACT_SALES f
INNER JOIN DIM_CUSTOMER c
    ON f.CUSTOMER_KEY = c.CUSTOMER_KEY
GROUP BY c.AGE_GROUP, c.GENDER
ORDER BY c.AGE_GROUP, c.GENDER;

-- Query 22: Repeat Customer vs. One-Time Buyer Analysis Using HAVING
WITH CUST_SUMMARY AS (
    SELECT
        c.CUSTOMER_KEY,
        COUNT(DISTINCT f.TRANSACTION_ID)    AS ORDER_COUNT,
        SUM(f.SALES)                        AS CUST_SALES,
        SUM(f.PROFIT)                       AS CUST_PROFIT
    FROM FACT_SALES f
    INNER JOIN DIM_CUSTOMER c
        ON f.CUSTOMER_KEY = c.CUSTOMER_KEY
    GROUP BY c.CUSTOMER_KEY
)
SELECT
    CASE WHEN ORDER_COUNT > 1 THEN 'Repeat Buyer' ELSE 'One-Time Buyer' END AS BUYER_TYPE,
    COUNT(*)                                                    AS CUSTOMER_COUNT,
    ROUND(SUM(CUST_SALES), 2)                                   AS TOTAL_SALES,
    ROUND(SUM(CUST_PROFIT), 2)                                  AS TOTAL_PROFIT,
    ROUND(AVG(ORDER_COUNT), 2)                                  AS AVG_ORDERS_PER_CUSTOMER
FROM CUST_SUMMARY
GROUP BY CASE WHEN ORDER_COUNT > 1 THEN 'Repeat Buyer' ELSE 'One-Time Buyer' END;
