-- =============================================================================
-- Script: 04_regional_analysis.sql
-- Purpose: Region, State, and City Sales, Margin, Rating & Returns (Queries 15 - 18)
-- Target RDBMS: Oracle Database
-- =============================================================================

-- Query 15: Regional Sales, Profit & Margin Contribution
SELECT
    g.REGION,
    COUNT(DISTINCT f.TRANSACTION_ID)                            AS TOTAL_ORDERS,
    COUNT(DISTINCT f.CUSTOMER_KEY)                              AS UNIQUE_CUSTOMERS,
    SUM(f.QUANTITY)                                             AS TOTAL_QUANTITY,
    ROUND(SUM(f.SALES), 2)                                      AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)                                     AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2)   AS PROFIT_MARGIN_PCT,
    ROUND(
        (SUM(f.SALES) / NULLIF(SUM(SUM(f.SALES)) OVER (), 0)) * 100, 2
    )                                                           AS SALES_CONTRIBUTION_PCT,
    ROUND(AVG(f.CUSTOMER_RATING), 2)                            AS AVG_RATING,
    ROUND(AVG(f.RETURN_FLAG) * 100, 2)                          AS RETURN_RATE_PCT
FROM FACT_SALES f
INNER JOIN DIM_GEOGRAPHY g
    ON f.GEOGRAPHY_KEY = g.GEOGRAPHY_KEY
GROUP BY g.REGION
ORDER BY TOTAL_SALES DESC;

-- Query 16: State-Level Performance Across All 16 States
SELECT
    g.REGION,
    g.STATE,
    COUNT(DISTINCT f.TRANSACTION_ID)                            AS TOTAL_ORDERS,
    ROUND(SUM(f.SALES), 2)                                      AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)                                     AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2)   AS PROFIT_MARGIN_PCT,
    ROUND(AVG(f.CUSTOMER_RATING), 2)                            AS AVG_RATING,
    ROUND(AVG(f.RETURN_FLAG) * 100, 2)                          AS RETURN_RATE_PCT
FROM FACT_SALES f
INNER JOIN DIM_GEOGRAPHY g
    ON f.GEOGRAPHY_KEY = g.GEOGRAPHY_KEY
GROUP BY g.REGION, g.STATE
ORDER BY TOTAL_SALES DESC;

-- Query 17: Top 15 Cities by Sales Revenue
WITH CITY_RANKED AS (
    SELECT
        g.REGION,
        g.STATE,
        g.CITY,
        COUNT(DISTINCT f.TRANSACTION_ID)                        AS TOTAL_ORDERS,
        ROUND(SUM(f.SALES), 2)                                  AS TOTAL_SALES,
        ROUND(SUM(f.PROFIT), 2)                                 AS TOTAL_PROFIT,
        ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2) AS PROFIT_MARGIN_PCT,
        ROW_NUMBER() OVER (ORDER BY SUM(f.SALES) DESC)          AS CITY_RANK
    FROM FACT_SALES f
    INNER JOIN DIM_GEOGRAPHY g
        ON f.GEOGRAPHY_KEY = g.GEOGRAPHY_KEY
    GROUP BY g.REGION, g.STATE, g.CITY
)
SELECT *
FROM CITY_RANKED
WHERE CITY_RANK <= 15
ORDER BY CITY_RANK;

-- Query 18: Region x Product Category Performance Matrix
SELECT
    g.REGION,
    p.PRODUCT_CATEGORY,
    COUNT(DISTINCT f.TRANSACTION_ID)                            AS TOTAL_ORDERS,
    ROUND(SUM(f.SALES), 2)                                      AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)                                     AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2)   AS PROFIT_MARGIN_PCT
FROM FACT_SALES f
INNER JOIN DIM_GEOGRAPHY g
    ON f.GEOGRAPHY_KEY = g.GEOGRAPHY_KEY
INNER JOIN DIM_PRODUCT p
    ON f.PRODUCT_KEY = p.PRODUCT_KEY
GROUP BY g.REGION, p.PRODUCT_CATEGORY
ORDER BY g.REGION, TOTAL_SALES DESC;
