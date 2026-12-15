-- =============================================================================
-- Script: 02_sales_trends.sql
-- Purpose: Yearly, Monthly, MoM, YoY, and Running Total Sales Trends (Queries 7 - 10)
-- Target RDBMS: Oracle Database
-- =============================================================================

-- Query 7: Monthly Sales, Profit, Orders, and Return Rate
SELECT
    d.YEAR,
    d.MONTH_NUM,
    d.MONTH_NAME,
    d.YEAR_MONTH,
    COUNT(DISTINCT f.TRANSACTION_ID)                            AS TOTAL_ORDERS,
    SUM(f.QUANTITY)                                             AS TOTAL_QUANTITY,
    ROUND(SUM(f.SALES), 2)                                      AS MONTHLY_SALES,
    ROUND(SUM(f.PROFIT), 2)                                     AS MONTHLY_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2)   AS PROFIT_MARGIN_PCT,
    ROUND(AVG(f.RETURN_FLAG) * 100, 2)                          AS RETURN_RATE_PCT
FROM FACT_SALES f
INNER JOIN DIM_DATE d
    ON f.ORDER_DATE_KEY = d.DATE_KEY
GROUP BY d.YEAR, d.MONTH_NUM, d.MONTH_NAME, d.YEAR_MONTH
ORDER BY d.YEAR, d.MONTH_NUM;

-- Query 8: Yearly Sales & YoY Growth Using LAG()
WITH YEARLY_SALES AS (
    SELECT
        d.YEAR,
        COUNT(DISTINCT f.TRANSACTION_ID)    AS TOTAL_ORDERS,
        SUM(f.QUANTITY)                     AS TOTAL_QUANTITY,
        SUM(f.SALES)                        AS TOTAL_SALES,
        SUM(f.PROFIT)                       AS TOTAL_PROFIT
    FROM FACT_SALES f
    INNER JOIN DIM_DATE d
        ON f.ORDER_DATE_KEY = d.DATE_KEY
    GROUP BY d.YEAR
)
SELECT
    YEAR,
    TOTAL_ORDERS,
    TOTAL_QUANTITY,
    ROUND(TOTAL_SALES, 2)                                       AS TOTAL_SALES,
    ROUND(TOTAL_PROFIT, 2)                                      AS TOTAL_PROFIT,
    ROUND((TOTAL_PROFIT / NULLIF(TOTAL_SALES, 0)) * 100, 2)     AS PROFIT_MARGIN_PCT,
    ROUND(LAG(TOTAL_SALES) OVER (ORDER BY YEAR), 2)             AS PREV_YEAR_SALES,
    ROUND(
        ((TOTAL_SALES - LAG(TOTAL_SALES) OVER (ORDER BY YEAR))
         / NULLIF(LAG(TOTAL_SALES) OVER (ORDER BY YEAR), 0)) * 100,
        2
    )                                                           AS YOY_SALES_GROWTH_PCT
FROM YEARLY_SALES
ORDER BY YEAR;

-- Query 9: Month-over-Month (MoM) Growth and Cumulative Running Total
WITH MONTHLY_TOTALS AS (
    SELECT
        d.YEAR,
        d.MONTH_NUM,
        d.YEAR_MONTH,
        SUM(f.SALES)    AS MONTHLY_SALES,
        SUM(f.PROFIT)   AS MONTHLY_PROFIT
    FROM FACT_SALES f
    INNER JOIN DIM_DATE d
        ON f.ORDER_DATE_KEY = d.DATE_KEY
    GROUP BY d.YEAR, d.MONTH_NUM, d.YEAR_MONTH
)
SELECT
    YEAR,
    MONTH_NUM,
    YEAR_MONTH,
    ROUND(MONTHLY_SALES, 2)                                     AS MONTHLY_SALES,
    ROUND(LAG(MONTHLY_SALES) OVER (ORDER BY YEAR, MONTH_NUM), 2) AS PREV_MONTH_SALES,
    ROUND(
        ((MONTHLY_SALES - LAG(MONTHLY_SALES) OVER (ORDER BY YEAR, MONTH_NUM))
         / NULLIF(LAG(MONTHLY_SALES) OVER (ORDER BY YEAR, MONTH_NUM), 0)) * 100,
        2
    )                                                           AS MOM_GROWTH_PCT,
    ROUND(
        SUM(MONTHLY_SALES) OVER (
            ORDER BY YEAR, MONTH_NUM
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ), 2
    )                                                           AS CUMULATIVE_SALES
FROM MONTHLY_TOTALS
ORDER BY YEAR, MONTH_NUM;

-- Query 10: Quarterly Performance Comparison
SELECT
    d.YEAR,
    d.QUARTER_NAME,
    COUNT(DISTINCT f.TRANSACTION_ID)                            AS TOTAL_ORDERS,
    ROUND(SUM(f.SALES), 2)                                      AS QUARTER_SALES,
    ROUND(SUM(f.PROFIT), 2)                                     AS QUARTER_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2)   AS PROFIT_MARGIN_PCT
FROM FACT_SALES f
INNER JOIN DIM_DATE d
    ON f.ORDER_DATE_KEY = d.DATE_KEY
GROUP BY d.YEAR, d.QUARTER, d.QUARTER_NAME
ORDER BY d.YEAR, d.QUARTER;
