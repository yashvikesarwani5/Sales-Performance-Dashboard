-- =============================================================================
-- Script: 02_sales_trends.sql
-- Purpose: Time-Series Trends, MoM/YoY Growth, and Running Totals (Queries 7 - 10, 19)
-- Target RDBMS: Oracle Database
-- =============================================================================

-- Query 7: Monthly Sales, Profit, Orders, and Margin
SELECT
    d.YEAR,
    d.MONTH_NUM,
    d.MONTH_NAME,
    d.YEAR_MONTH,
    COUNT(DISTINCT f.ORDER_ID)                                  AS TOTAL_ORDERS,
    SUM(f.QUANTITY)                                             AS TOTAL_QUANTITY,
    ROUND(SUM(f.SALES), 2)                                      AS MONTHLY_SALES,
    ROUND(SUM(f.PROFIT), 2)                                     AS MONTHLY_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2)   AS PROFIT_MARGIN_PCT
FROM FACT_SALES f
INNER JOIN DIM_DATE d
    ON f.ORDER_DATE_KEY = d.DATE_KEY
GROUP BY
    d.YEAR,
    d.MONTH_NUM,
    d.MONTH_NAME,
    d.YEAR_MONTH
ORDER BY
    d.YEAR,
    d.MONTH_NUM;

-- Query 8: Yearly Sales, Profit, Orders, AOV, and Margin
SELECT
    d.YEAR,
    COUNT(DISTINCT f.ORDER_ID)                                  AS TOTAL_ORDERS,
    COUNT(*)                                                    AS LINE_ITEMS,
    SUM(f.QUANTITY)                                             AS TOTAL_QUANTITY,
    ROUND(SUM(f.SALES), 4)                                      AS YEARLY_SALES,
    ROUND(SUM(f.PROFIT), 4)                                     AS YEARLY_PROFIT,
    ROUND(SUM(f.SALES) / NULLIF(COUNT(DISTINCT f.ORDER_ID), 0), 2) AS AVG_ORDER_VALUE,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2)   AS PROFIT_MARGIN_PCT
FROM FACT_SALES f
INNER JOIN DIM_DATE d
    ON f.ORDER_DATE_KEY = d.DATE_KEY
GROUP BY d.YEAR
ORDER BY d.YEAR;

-- Query 9: Month-over-Month (MoM) Sales Growth Using CTE and LAG()
WITH MONTHLY_AGG AS (
    SELECT
        d.YEAR,
        d.MONTH_NUM,
        d.YEAR_MONTH,
        SUM(f.SALES)  AS MONTHLY_SALES,
        SUM(f.PROFIT) AS MONTHLY_PROFIT
    FROM FACT_SALES f
    INNER JOIN DIM_DATE d
        ON f.ORDER_DATE_KEY = d.DATE_KEY
    GROUP BY d.YEAR, d.MONTH_NUM, d.YEAR_MONTH
)
SELECT
    YEAR_MONTH,
    ROUND(MONTHLY_SALES, 2)                                             AS MONTHLY_SALES,
    ROUND(LAG(MONTHLY_SALES) OVER (ORDER BY YEAR, MONTH_NUM), 2)        AS PREV_MONTH_SALES,
    ROUND(
        MONTHLY_SALES - LAG(MONTHLY_SALES) OVER (ORDER BY YEAR, MONTH_NUM), 2
    )                                                                   AS MOM_DIFF,
    ROUND(
        ((MONTHLY_SALES - LAG(MONTHLY_SALES) OVER (ORDER BY YEAR, MONTH_NUM))
         / NULLIF(LAG(MONTHLY_SALES) OVER (ORDER BY YEAR, MONTH_NUM), 0)) * 100,
        2
    )                                                                   AS MOM_GROWTH_PCT
FROM MONTHLY_AGG
ORDER BY YEAR, MONTH_NUM;

-- Query 10: Year-over-Year (YoY) Sales and Profit Growth Using CTE and LAG()
WITH YEARLY_AGG AS (
    SELECT
        d.YEAR,
        SUM(f.SALES)               AS YEARLY_SALES,
        SUM(f.PROFIT)              AS YEARLY_PROFIT,
        COUNT(DISTINCT f.ORDER_ID) AS TOTAL_ORDERS
    FROM FACT_SALES f
    INNER JOIN DIM_DATE d
        ON f.ORDER_DATE_KEY = d.DATE_KEY
    GROUP BY d.YEAR
)
SELECT
    YEAR,
    TOTAL_ORDERS,
    ROUND(YEARLY_SALES, 2)                                          AS YEARLY_SALES,
    ROUND(LAG(YEARLY_SALES) OVER (ORDER BY YEAR), 2)                AS PREV_YEAR_SALES,
    ROUND(
        ((YEARLY_SALES - LAG(YEARLY_SALES) OVER (ORDER BY YEAR))
         / NULLIF(LAG(YEARLY_SALES) OVER (ORDER BY YEAR), 0)) * 100,
        2
    )                                                               AS YOY_SALES_GROWTH_PCT,
    ROUND(YEARLY_PROFIT, 2)                                         AS YEARLY_PROFIT,
    ROUND(
        ((YEARLY_PROFIT - LAG(YEARLY_PROFIT) OVER (ORDER BY YEAR))
         / NULLIF(LAG(YEARLY_PROFIT) OVER (ORDER BY YEAR), 0)) * 100,
        2
    )                                                               AS YOY_PROFIT_GROWTH_PCT
FROM YEARLY_AGG
ORDER BY YEAR;

-- Query 19: Running Total of Monthly Sales (Cumulative & YTD) Using SUM() OVER()
WITH MONTHLY_TOTALS AS (
    SELECT
        d.YEAR,
        d.MONTH_NUM,
        d.YEAR_MONTH,
        SUM(f.SALES)  AS MONTHLY_SALES,
        SUM(f.PROFIT) AS MONTHLY_PROFIT
    FROM FACT_SALES f
    INNER JOIN DIM_DATE d
        ON f.ORDER_DATE_KEY = d.DATE_KEY
    GROUP BY d.YEAR, d.MONTH_NUM, d.YEAR_MONTH
)
SELECT
    YEAR,
    MONTH_NUM,
    YEAR_MONTH,
    ROUND(MONTHLY_SALES, 2) AS MONTHLY_SALES,
    ROUND(
        SUM(MONTHLY_SALES) OVER (
            PARTITION BY YEAR
            ORDER BY MONTH_NUM
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ), 2
    ) AS YTD_RUNNING_SALES,
    ROUND(
        SUM(MONTHLY_SALES) OVER (
            ORDER BY YEAR, MONTH_NUM
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ), 2
    ) AS CUMULATIVE_ALL_TIME_SALES
FROM MONTHLY_TOTALS
ORDER BY YEAR, MONTH_NUM;
