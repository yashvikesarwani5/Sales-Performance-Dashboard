-- =============================================================================
-- Script: 01_basic_kpis.sql
-- Purpose: Executive Core Sales KPIs (Queries 1 - 6)
-- Target RDBMS: Oracle Database
-- =============================================================================

-- Query 1: Total Net Sales Revenue
SELECT
    ROUND(SUM(f.SALES), 2) AS TOTAL_SALES
FROM FACT_SALES f;

-- Query 2: Total Net Profit and Total Cost
SELECT
    ROUND(SUM(f.COST), 2)   AS TOTAL_COST,
    ROUND(SUM(f.PROFIT), 2) AS TOTAL_PROFIT
FROM FACT_SALES f;

-- Query 3: Total Quantity Sold
SELECT
    SUM(f.QUANTITY) AS TOTAL_QUANTITY
FROM FACT_SALES f;

-- Query 4: Total Distinct Transactions and Customers
SELECT
    COUNT(DISTINCT f.TRANSACTION_ID) AS TOTAL_TRANSACTIONS,
    COUNT(DISTINCT f.CUSTOMER_KEY)   AS TOTAL_CUSTOMERS
FROM FACT_SALES f;

-- Query 5: Average Order Value (AOV) and Units Per Transaction
SELECT
    COUNT(DISTINCT f.TRANSACTION_ID)                                    AS TOTAL_ORDERS,
    ROUND(SUM(f.SALES), 2)                                              AS TOTAL_SALES,
    ROUND(SUM(f.SALES) / NULLIF(COUNT(DISTINCT f.TRANSACTION_ID), 0), 2) AS AVG_ORDER_VALUE,
    ROUND(AVG(f.PROFIT), 2)                                             AS AVG_PROFIT_PER_ORDER,
    ROUND(AVG(f.QUANTITY), 2)                                           AS AVG_UNITS_PER_ORDER
FROM FACT_SALES f;

-- Query 6: Overall Profit Margin, Satisfaction Rating, and Return Rate
SELECT
    ROUND(SUM(f.SALES), 2)                                              AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)                                             AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2)           AS PROFIT_MARGIN_PCT,
    ROUND(AVG(f.DISCOUNT) * 100, 2)                                     AS AVG_DISCOUNT_PCT,
    ROUND(AVG(f.CUSTOMER_RATING), 2)                                    AS AVG_CUSTOMER_RATING,
    SUM(f.RETURN_FLAG)                                                  AS TOTAL_RETURNS,
    ROUND(AVG(f.RETURN_FLAG) * 100, 2)                                  AS RETURN_RATE_PCT
FROM FACT_SALES f;
