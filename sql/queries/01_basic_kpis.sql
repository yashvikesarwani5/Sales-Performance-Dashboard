-- =============================================================================
-- Script: 01_basic_kpis.sql
-- Purpose: Executive Core Sales KPIs (Queries 1 - 6)
-- Target RDBMS: Oracle Database
-- =============================================================================

-- Query 1: Total Sales Revenue
SELECT
    ROUND(SUM(f.SALES), 4) AS TOTAL_SALES
FROM FACT_SALES f;

-- Query 2: Total Net Profit
SELECT
    ROUND(SUM(f.PROFIT), 4) AS TOTAL_PROFIT
FROM FACT_SALES f;

-- Query 3: Total Quantity Sold
SELECT
    SUM(f.QUANTITY) AS TOTAL_QUANTITY
FROM FACT_SALES f;

-- Query 4: Total Distinct Orders
SELECT
    COUNT(DISTINCT f.ORDER_ID) AS TOTAL_ORDERS
FROM FACT_SALES f;

-- Query 5: Average Order Value (AOV) using CTE at Order Grain
WITH ORDER_TOTALS AS (
    SELECT
        f.ORDER_ID,
        SUM(f.SALES)    AS ORDER_SALES,
        SUM(f.PROFIT)   AS ORDER_PROFIT,
        SUM(f.QUANTITY) AS ORDER_QUANTITY
    FROM FACT_SALES f
    GROUP BY f.ORDER_ID
)
SELECT
    COUNT(*)                                AS TOTAL_ORDERS,
    ROUND(SUM(ORDER_SALES), 4)              AS TOTAL_SALES,
    ROUND(AVG(ORDER_SALES), 2)              AS AVG_ORDER_VALUE,
    ROUND(AVG(ORDER_PROFIT), 2)             AS AVG_ORDER_PROFIT,
    ROUND(AVG(ORDER_QUANTITY), 2)           AS AVG_UNITS_PER_ORDER
FROM ORDER_TOTALS;

-- Query 6: Overall Profit Margin, Cost Ratio, and Profitability Health
SELECT
    ROUND(SUM(f.SALES), 4)                                                      AS TOTAL_SALES,
    ROUND(SUM(f.COST_AMOUNT), 4)                                                AS TOTAL_COST,
    ROUND(SUM(f.PROFIT), 4)                                                     AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2)                   AS PROFIT_MARGIN_PCT,
    SUM(CASE WHEN f.PROFIT < 0 THEN 1 ELSE 0 END)                               AS LOSS_MAKING_LINES,
    ROUND(
        (SUM(CASE WHEN f.PROFIT < 0 THEN 1 ELSE 0 END) / COUNT(*)) * 100, 2
    )                                                                           AS LOSS_LINE_PCT
FROM FACT_SALES f;
