-- =============================================================================
-- Script: 04_regional_analysis.sql
-- Purpose: Regional Sales, Profit, and Contribution Analysis (Queries 14 - 15, 20)
-- Target RDBMS: Oracle Database
-- =============================================================================

-- Query 14: Sales by Region
SELECT
    g.REGION,
    COUNT(DISTINCT f.ORDER_ID)                                  AS TOTAL_ORDERS,
    COUNT(DISTINCT f.CUSTOMER_KEY)                              AS UNIQUE_CUSTOMERS,
    SUM(f.QUANTITY)                                             AS TOTAL_QUANTITY,
    ROUND(SUM(f.SALES), 2)                                      AS TOTAL_SALES,
    ROUND(SUM(f.SALES) / NULLIF(COUNT(DISTINCT f.ORDER_ID), 0), 2) AS AVG_ORDER_VALUE,
    RANK() OVER (ORDER BY SUM(f.SALES) DESC)                    AS SALES_RANK
FROM FACT_SALES f
INNER JOIN DIM_GEOGRAPHY g
    ON f.GEOGRAPHY_KEY = g.GEOGRAPHY_KEY
GROUP BY g.REGION
ORDER BY TOTAL_SALES DESC;

-- Query 15: Profit and Margin by Region and State (Top Performing & Loss States)
SELECT
    g.REGION,
    g.STATE,
    COUNT(DISTINCT f.ORDER_ID)                                  AS TOTAL_ORDERS,
    ROUND(SUM(f.SALES), 2)                                      AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)                                     AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2)   AS PROFIT_MARGIN_PCT,
    DENSE_RANK() OVER (
        PARTITION BY g.REGION
        ORDER BY SUM(f.PROFIT) DESC
    )                                                           AS PROFIT_RANK_IN_REGION
FROM FACT_SALES f
INNER JOIN DIM_GEOGRAPHY g
    ON f.GEOGRAPHY_KEY = g.GEOGRAPHY_KEY
GROUP BY
    g.REGION,
    g.STATE
HAVING SUM(f.SALES) > 0
ORDER BY
    g.REGION,
    TOTAL_PROFIT DESC;

-- Query 20: Regional Contribution to Overall Sales & Profit (Using LEFT JOIN & SUM() OVER())
WITH REGIONAL_PERF AS (
    SELECT
        g.REGION,
        COUNT(DISTINCT g.STATE)         AS STATES_COVERED,
        COUNT(DISTINCT g.CITY)          AS CITIES_COVERED,
        COUNT(f.SALES_LINE_KEY)         AS LINE_ITEMS,
        NVL(SUM(f.SALES), 0)            AS REGION_SALES,
        NVL(SUM(f.PROFIT), 0)           AS REGION_PROFIT
    FROM DIM_GEOGRAPHY g
    LEFT JOIN FACT_SALES f
        ON g.GEOGRAPHY_KEY = f.GEOGRAPHY_KEY
    GROUP BY g.REGION
)
SELECT
    REGION,
    STATES_COVERED,
    CITIES_COVERED,
    LINE_ITEMS,
    ROUND(REGION_SALES, 2)                                                      AS REGION_SALES,
    ROUND(
        (REGION_SALES / NULLIF(SUM(REGION_SALES) OVER (), 0)) * 100, 2
    )                                                                           AS SALES_CONTRIBUTION_PCT,
    ROUND(REGION_PROFIT, 2)                                                     AS REGION_PROFIT,
    ROUND(
        (REGION_PROFIT / NULLIF(SUM(REGION_PROFIT) OVER (), 0)) * 100, 2
    )                                                                           AS PROFIT_CONTRIBUTION_PCT,
    ROUND((REGION_PROFIT / NULLIF(REGION_SALES, 0)) * 100, 2)                   AS PROFIT_MARGIN_PCT
FROM REGIONAL_PERF
ORDER BY REGION_SALES DESC;
