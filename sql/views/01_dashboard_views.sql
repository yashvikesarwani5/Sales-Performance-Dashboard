-- =============================================================================
-- Script: 01_dashboard_views.sql
-- Purpose: Create 7 Reusable Power BI Views on Star Schema
-- Target RDBMS: Oracle Database (12c / 19c / 21c / 23ai)
-- Note: Each view aggregates at exact fact/dimension grain with 1-to-1 PK joins
--       to guarantee zero duplicate sales or fan-out inflation.
-- =============================================================================

-- 1. Executive KPI Summary View
CREATE OR REPLACE VIEW VW_SALES_KPI AS
SELECT
    COUNT(*)                                                        AS TOTAL_LINE_ITEMS,
    COUNT(DISTINCT f.ORDER_ID)                                      AS TOTAL_ORDERS,
    COUNT(DISTINCT f.CUSTOMER_KEY)                                  AS ACTIVE_CUSTOMERS,
    COUNT(DISTINCT f.PRODUCT_KEY)                                   AS ACTIVE_PRODUCTS,
    SUM(f.QUANTITY)                                                 AS TOTAL_QUANTITY,
    ROUND(SUM(f.GROSS_SALES), 4)                                    AS TOTAL_GROSS_SALES,
    ROUND(SUM(f.DISCOUNT_AMOUNT), 4)                                AS TOTAL_DISCOUNT_AMOUNT,
    ROUND(SUM(f.SALES), 4)                                          AS TOTAL_SALES,
    ROUND(SUM(f.COST_AMOUNT), 4)                                    AS TOTAL_COST,
    ROUND(SUM(f.PROFIT), 4)                                         AS TOTAL_PROFIT,
    ROUND(SUM(f.SALES) / NULLIF(COUNT(DISTINCT f.ORDER_ID), 0), 2)  AS AVG_ORDER_VALUE,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2)       AS PROFIT_MARGIN_PCT,
    ROUND(AVG(f.DISCOUNT) * 100, 2)                                 AS AVG_DISCOUNT_PCT,
    ROUND(AVG(f.SHIPPING_DAYS), 2)                                  AS AVG_SHIPPING_DAYS
FROM FACT_SALES f;

-- 2. Monthly Sales Trend View (with MoM & Cumulative Running Totals)
CREATE OR REPLACE VIEW VW_MONTHLY_SALES AS
WITH MONTHLY_BASE AS (
    SELECT
        d.YEAR,
        d.QUARTER,
        d.QUARTER_NAME,
        d.MONTH_NUM,
        d.MONTH_NAME,
        d.MONTH_SHORT,
        d.YEAR_MONTH,
        COUNT(DISTINCT f.ORDER_ID)  AS TOTAL_ORDERS,
        SUM(f.QUANTITY)             AS TOTAL_QUANTITY,
        SUM(f.SALES)                AS MONTHLY_SALES,
        SUM(f.PROFIT)               AS MONTHLY_PROFIT,
        SUM(f.DISCOUNT_AMOUNT)      AS MONTHLY_DISCOUNT
    FROM FACT_SALES f
    INNER JOIN DIM_DATE d
        ON f.ORDER_DATE_KEY = d.DATE_KEY
    GROUP BY
        d.YEAR,
        d.QUARTER,
        d.QUARTER_NAME,
        d.MONTH_NUM,
        d.MONTH_NAME,
        d.MONTH_SHORT,
        d.YEAR_MONTH
)
SELECT
    YEAR,
    QUARTER,
    QUARTER_NAME,
    MONTH_NUM,
    MONTH_NAME,
    MONTH_SHORT,
    YEAR_MONTH,
    TOTAL_ORDERS,
    TOTAL_QUANTITY,
    ROUND(MONTHLY_SALES, 4)                                         AS MONTHLY_SALES,
    ROUND(MONTHLY_PROFIT, 4)                                        AS MONTHLY_PROFIT,
    ROUND(MONTHLY_DISCOUNT, 4)                                      AS MONTHLY_DISCOUNT,
    ROUND((MONTHLY_PROFIT / NULLIF(MONTHLY_SALES, 0)) * 100, 2)     AS PROFIT_MARGIN_PCT,
    ROUND(LAG(MONTHLY_SALES) OVER (ORDER BY YEAR, MONTH_NUM), 4)    AS PREV_MONTH_SALES,
    ROUND(
        ((MONTHLY_SALES - LAG(MONTHLY_SALES) OVER (ORDER BY YEAR, MONTH_NUM))
         / NULLIF(LAG(MONTHLY_SALES) OVER (ORDER BY YEAR, MONTH_NUM), 0)) * 100,
        2
    )                                                               AS MOM_GROWTH_PCT,
    ROUND(
        SUM(MONTHLY_SALES) OVER (
            PARTITION BY YEAR
            ORDER BY MONTH_NUM
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ), 4
    )                                                               AS YTD_RUNNING_SALES
FROM MONTHLY_BASE;

-- 3. Top 10 Products by Revenue View
CREATE OR REPLACE VIEW VW_TOP_10_PRODUCTS AS
SELECT
    REVENUE_RANK,
    PRODUCT_KEY,
    PRODUCT_ID,
    PRODUCT_NAME,
    CATEGORY,
    SUB_CATEGORY,
    TOTAL_ORDERS,
    UNITS_SOLD,
    TOTAL_SALES,
    TOTAL_PROFIT,
    PROFIT_MARGIN_PCT
FROM (
    SELECT
        p.PRODUCT_KEY,
        p.PRODUCT_ID,
        p.PRODUCT_NAME,
        p.CATEGORY,
        p.SUB_CATEGORY,
        COUNT(DISTINCT f.ORDER_ID)                                  AS TOTAL_ORDERS,
        SUM(f.QUANTITY)                                             AS UNITS_SOLD,
        ROUND(SUM(f.SALES), 4)                                      AS TOTAL_SALES,
        ROUND(SUM(f.PROFIT), 4)                                     AS TOTAL_PROFIT,
        ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2)   AS PROFIT_MARGIN_PCT,
        ROW_NUMBER() OVER (ORDER BY SUM(f.SALES) DESC)              AS REVENUE_RANK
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
WHERE REVENUE_RANK <= 10;

-- 4. Regional & State Sales Performance View
CREATE OR REPLACE VIEW VW_REGIONAL_SALES AS
SELECT
    g.COUNTRY,
    g.REGION,
    g.STATE,
    COUNT(DISTINCT f.ORDER_ID)                                      AS TOTAL_ORDERS,
    COUNT(DISTINCT f.CUSTOMER_KEY)                                  AS UNIQUE_CUSTOMERS,
    SUM(f.QUANTITY)                                                 AS TOTAL_QUANTITY,
    ROUND(SUM(f.SALES), 4)                                          AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 4)                                         AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2)       AS PROFIT_MARGIN_PCT,
    ROUND(SUM(f.SALES) / NULLIF(COUNT(DISTINCT f.ORDER_ID), 0), 2)  AS AVG_ORDER_VALUE,
    ROUND(
        (SUM(f.SALES) / NULLIF(SUM(SUM(f.SALES)) OVER (), 0)) * 100, 2
    )                                                               AS NATIONAL_SALES_SHARE_PCT
FROM FACT_SALES f
INNER JOIN DIM_GEOGRAPHY g
    ON f.GEOGRAPHY_KEY = g.GEOGRAPHY_KEY
GROUP BY
    g.COUNTRY,
    g.REGION,
    g.STATE;

-- 5. Category & Sub-Category Sales Performance View
CREATE OR REPLACE VIEW VW_CATEGORY_SALES AS
SELECT
    p.CATEGORY,
    p.SUB_CATEGORY,
    COUNT(DISTINCT f.ORDER_ID)                                      AS TOTAL_ORDERS,
    COUNT(*)                                                        AS LINE_ITEMS,
    SUM(f.QUANTITY)                                                 AS TOTAL_QUANTITY,
    ROUND(SUM(f.GROSS_SALES), 4)                                    AS TOTAL_GROSS_SALES,
    ROUND(SUM(f.DISCOUNT_AMOUNT), 4)                                AS TOTAL_DISCOUNT_AMOUNT,
    ROUND(SUM(f.SALES), 4)                                          AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 4)                                         AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2)       AS PROFIT_MARGIN_PCT,
    ROUND(AVG(f.DISCOUNT) * 100, 2)                                 AS AVG_DISCOUNT_PCT,
    ROUND(
        (SUM(f.SALES) / NULLIF(SUM(SUM(f.SALES)) OVER (), 0)) * 100, 2
    )                                                               AS SALES_SHARE_PCT
FROM FACT_SALES f
INNER JOIN DIM_PRODUCT p
    ON f.PRODUCT_KEY = p.PRODUCT_KEY
GROUP BY
    p.CATEGORY,
    p.SUB_CATEGORY;

-- 6. Customer Performance View
CREATE OR REPLACE VIEW VW_CUSTOMER_PERFORMANCE AS
SELECT
    c.CUSTOMER_KEY,
    c.CUSTOMER_ID,
    c.CUSTOMER_NAME,
    c.SEGMENT,
    COUNT(DISTINCT f.ORDER_ID)                                      AS TOTAL_ORDERS,
    COUNT(*)                                                        AS LINE_ITEMS,
    SUM(f.QUANTITY)                                                 AS TOTAL_QUANTITY,
    ROUND(SUM(f.SALES), 4)                                          AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 4)                                         AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2)       AS PROFIT_MARGIN_PCT,
    ROUND(SUM(f.SALES) / NULLIF(COUNT(DISTINCT f.ORDER_ID), 0), 2)  AS AVG_ORDER_VALUE,
    MIN(od.FULL_DATE)                                               AS FIRST_ORDER_DATE,
    MAX(od.FULL_DATE)                                               AS LAST_ORDER_DATE,
    RANK() OVER (ORDER BY SUM(f.SALES) DESC)                        AS REVENUE_RANK
FROM FACT_SALES f
INNER JOIN DIM_CUSTOMER c
    ON f.CUSTOMER_KEY = c.CUSTOMER_KEY
INNER JOIN DIM_DATE od
    ON f.ORDER_DATE_KEY = od.DATE_KEY
GROUP BY
    c.CUSTOMER_KEY,
    c.CUSTOMER_ID,
    c.CUSTOMER_NAME,
    c.SEGMENT;

-- 7. Shipping Mode & Fulfillment SLA Analysis View
CREATE OR REPLACE VIEW VW_SHIPPING_ANALYSIS AS
SELECT
    f.SHIP_MODE,
    d.YEAR,
    COUNT(DISTINCT f.ORDER_ID)                                      AS TOTAL_ORDERS,
    COUNT(*)                                                        AS LINE_ITEMS,
    SUM(f.QUANTITY)                                                 AS TOTAL_QUANTITY,
    ROUND(AVG(f.SHIPPING_DAYS), 2)                                  AS AVG_SHIPPING_DAYS,
    MIN(f.SHIPPING_DAYS)                                            AS MIN_SHIPPING_DAYS,
    MAX(f.SHIPPING_DAYS)                                            AS MAX_SHIPPING_DAYS,
    SUM(CASE WHEN f.SHIPPING_DAYS <= 2 THEN 1 ELSE 0 END)           AS FAST_SHIP_LINES_LE_2D,
    SUM(CASE WHEN f.SHIPPING_DAYS > 5 THEN 1 ELSE 0 END)            AS SLOW_SHIP_LINES_GT_5D,
    ROUND(SUM(f.SALES), 4)                                          AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 4)                                         AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2)       AS PROFIT_MARGIN_PCT
FROM FACT_SALES f
INNER JOIN DIM_DATE d
    ON f.ORDER_DATE_KEY = d.DATE_KEY
GROUP BY
    f.SHIP_MODE,
    d.YEAR;
