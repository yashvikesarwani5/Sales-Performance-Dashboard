-- =============================================================================
-- Script: 01_dashboard_views.sql
-- Purpose: Create 9 Reusable Power BI Views on Retail Star Schema
-- Target RDBMS: Oracle Database (12c / 19c / 21c / 23ai)
-- =============================================================================

-- 1. Executive KPI Summary View
CREATE OR REPLACE VIEW VW_SALES_KPI AS
SELECT
    COUNT(DISTINCT f.TRANSACTION_ID)                                    AS TOTAL_ORDERS,
    COUNT(DISTINCT f.CUSTOMER_KEY)                                      AS ACTIVE_CUSTOMERS,
    COUNT(DISTINCT f.PRODUCT_KEY)                                       AS ACTIVE_PRODUCTS,
    SUM(f.QUANTITY)                                                     AS TOTAL_QUANTITY,
    ROUND(SUM(f.GROSS_SALES), 2)                                        AS TOTAL_GROSS_SALES,
    ROUND(SUM(f.DISCOUNT_AMOUNT), 2)                                    AS TOTAL_DISCOUNT_AMOUNT,
    ROUND(SUM(f.SALES), 2)                                              AS TOTAL_SALES,
    ROUND(SUM(f.COST), 2)                                               AS TOTAL_COST,
    ROUND(SUM(f.PROFIT), 2)                                             AS TOTAL_PROFIT,
    ROUND(SUM(f.SALES) / NULLIF(COUNT(DISTINCT f.TRANSACTION_ID), 0), 2) AS AVG_ORDER_VALUE,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2)           AS PROFIT_MARGIN_PCT,
    ROUND(AVG(f.DISCOUNT) * 100, 2)                                     AS AVG_DISCOUNT_PCT,
    ROUND(AVG(f.DELIVERY_DAYS), 2)                                      AS AVG_DELIVERY_DAYS,
    ROUND(AVG(f.CUSTOMER_RATING), 2)                                    AS AVG_CUSTOMER_RATING,
    SUM(f.RETURN_FLAG)                                                  AS TOTAL_RETURNS,
    ROUND(AVG(f.RETURN_FLAG) * 100, 2)                                  AS RETURN_RATE_PCT
FROM FACT_SALES f;

-- 2. Monthly Sales Trend View (with MoM Growth & Cumulative YTD Running Totals)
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
        COUNT(DISTINCT f.TRANSACTION_ID)    AS TOTAL_ORDERS,
        SUM(f.QUANTITY)                     AS TOTAL_QUANTITY,
        SUM(f.SALES)                        AS MONTHLY_SALES,
        SUM(f.PROFIT)                       AS MONTHLY_PROFIT,
        AVG(f.RETURN_FLAG) * 100            AS RETURN_RATE_PCT
    FROM FACT_SALES f
    INNER JOIN DIM_DATE d
        ON f.ORDER_DATE_KEY = d.DATE_KEY
    GROUP BY
        d.YEAR, d.QUARTER, d.QUARTER_NAME, d.MONTH_NUM,
        d.MONTH_NAME, d.MONTH_SHORT, d.YEAR_MONTH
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
    ROUND(MONTHLY_SALES, 2)                                         AS MONTHLY_SALES,
    ROUND(MONTHLY_PROFIT, 2)                                        AS MONTHLY_PROFIT,
    ROUND((MONTHLY_PROFIT / NULLIF(MONTHLY_SALES, 0)) * 100, 2)     AS PROFIT_MARGIN_PCT,
    ROUND(RETURN_RATE_PCT, 2)                                       AS RETURN_RATE_PCT,
    ROUND(LAG(MONTHLY_SALES) OVER (ORDER BY YEAR, MONTH_NUM), 2)    AS PREV_MONTH_SALES,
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
        ), 2
    )                                                               AS YTD_RUNNING_SALES
FROM MONTHLY_BASE;

-- 3. Top 10 Products by Revenue View
CREATE OR REPLACE VIEW VW_TOP_10_PRODUCTS AS
SELECT
    REVENUE_RANK,
    PRODUCT_KEY,
    PRODUCT_CATEGORY,
    PRODUCT_NAME,
    TOTAL_ORDERS,
    TOTAL_QUANTITY,
    TOTAL_SALES,
    TOTAL_PROFIT,
    PROFIT_MARGIN_PCT,
    AVG_RATING,
    RETURN_RATE_PCT
FROM (
    SELECT
        p.PRODUCT_KEY,
        p.PRODUCT_CATEGORY,
        p.PRODUCT_NAME,
        COUNT(DISTINCT f.TRANSACTION_ID)                        AS TOTAL_ORDERS,
        SUM(f.QUANTITY)                                         AS TOTAL_QUANTITY,
        ROUND(SUM(f.SALES), 2)                                  AS TOTAL_SALES,
        ROUND(SUM(f.PROFIT), 2)                                 AS TOTAL_PROFIT,
        ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2) AS PROFIT_MARGIN_PCT,
        ROUND(AVG(f.CUSTOMER_RATING), 2)                        AS AVG_RATING,
        ROUND(AVG(f.RETURN_FLAG) * 100, 2)                      AS RETURN_RATE_PCT,
        ROW_NUMBER() OVER (ORDER BY SUM(f.SALES) DESC)          AS REVENUE_RANK
    FROM FACT_SALES f
    INNER JOIN DIM_PRODUCT p
        ON f.PRODUCT_KEY = p.PRODUCT_KEY
    GROUP BY p.PRODUCT_KEY, p.PRODUCT_CATEGORY, p.PRODUCT_NAME
)
WHERE REVENUE_RANK <= 10;

-- 4. Regional & State Performance View
CREATE OR REPLACE VIEW VW_REGIONAL_SALES AS
SELECT
    g.REGION,
    g.STATE,
    COUNT(DISTINCT f.TRANSACTION_ID)                            AS TOTAL_ORDERS,
    COUNT(DISTINCT f.CUSTOMER_KEY)                              AS UNIQUE_CUSTOMERS,
    SUM(f.QUANTITY)                                             AS TOTAL_QUANTITY,
    ROUND(SUM(f.SALES), 2)                                      AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)                                     AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2)   AS PROFIT_MARGIN_PCT,
    ROUND(
        (SUM(f.SALES) / NULLIF(SUM(SUM(f.SALES)) OVER (), 0)) * 100, 2
    )                                                           AS NATIONAL_SALES_SHARE_PCT,
    ROUND(AVG(f.CUSTOMER_RATING), 2)                            AS AVG_RATING,
    ROUND(AVG(f.RETURN_FLAG) * 100, 2)                          AS RETURN_RATE_PCT
FROM FACT_SALES f
INNER JOIN DIM_GEOGRAPHY g
    ON f.GEOGRAPHY_KEY = g.GEOGRAPHY_KEY
GROUP BY g.REGION, g.STATE;

-- 5. Category Performance View
CREATE OR REPLACE VIEW VW_CATEGORY_SALES AS
SELECT
    p.PRODUCT_CATEGORY,
    COUNT(DISTINCT f.TRANSACTION_ID)                            AS TOTAL_ORDERS,
    SUM(f.QUANTITY)                                             AS TOTAL_QUANTITY,
    ROUND(SUM(f.SALES), 2)                                      AS TOTAL_SALES,
    ROUND(SUM(f.COST), 2)                                       AS TOTAL_COST,
    ROUND(SUM(f.PROFIT), 2)                                     AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2)   AS PROFIT_MARGIN_PCT,
    ROUND(AVG(f.DISCOUNT) * 100, 2)                             AS AVG_DISCOUNT_PCT,
    ROUND(AVG(f.CUSTOMER_RATING), 2)                            AS AVG_RATING,
    ROUND(AVG(f.RETURN_FLAG) * 100, 2)                          AS RETURN_RATE_PCT
FROM FACT_SALES f
INNER JOIN DIM_PRODUCT p
    ON f.PRODUCT_KEY = p.PRODUCT_KEY
GROUP BY p.PRODUCT_CATEGORY;

-- 6. Customer Performance & Demographics View
CREATE OR REPLACE VIEW VW_CUSTOMER_PERFORMANCE AS
SELECT
    c.CUSTOMER_KEY,
    c.CUSTOMER_ID,
    c.GENDER,
    c.AGE,
    c.AGE_GROUP,
    c.INCOME,
    c.INCOME_BRACKET,
    COUNT(DISTINCT f.TRANSACTION_ID)                            AS TOTAL_ORDERS,
    SUM(f.QUANTITY)                                             AS TOTAL_QUANTITY,
    ROUND(SUM(f.SALES), 2)                                      AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)                                     AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2)   AS PROFIT_MARGIN_PCT,
    ROUND(AVG(f.CUSTOMER_RATING), 2)                            AS AVG_RATING,
    SUM(f.RETURN_FLAG)                                          AS RETURN_COUNT,
    CASE WHEN COUNT(DISTINCT f.TRANSACTION_ID) > 1 THEN 'Repeat' ELSE 'Single-Order' END AS CUSTOMER_TYPE,
    RANK() OVER (ORDER BY SUM(f.SALES) DESC)                    AS REVENUE_RANK
FROM FACT_SALES f
INNER JOIN DIM_CUSTOMER c
    ON f.CUSTOMER_KEY = c.CUSTOMER_KEY
GROUP BY
    c.CUSTOMER_KEY, c.CUSTOMER_ID, c.GENDER, c.AGE,
    c.AGE_GROUP, c.INCOME, c.INCOME_BRACKET;

-- 7. Delivery Mode & SLA Performance View
CREATE OR REPLACE VIEW VW_SHIPPING_ANALYSIS AS
SELECT
    f.DELIVERY_MODE,
    COUNT(DISTINCT f.TRANSACTION_ID)                            AS TOTAL_ORDERS,
    ROUND(AVG(f.DELIVERY_DAYS), 2)                              AS AVG_DELIVERY_DAYS,
    MIN(f.DELIVERY_DAYS)                                        AS MIN_DELIVERY_DAYS,
    MAX(f.DELIVERY_DAYS)                                        AS MAX_DELIVERY_DAYS,
    ROUND(SUM(f.SALES), 2)                                      AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)                                     AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2)   AS PROFIT_MARGIN_PCT,
    ROUND(AVG(f.CUSTOMER_RATING), 2)                            AS AVG_RATING,
    ROUND(AVG(f.RETURN_FLAG) * 100, 2)                          AS RETURN_RATE_PCT
FROM FACT_SALES f
GROUP BY f.DELIVERY_MODE;

-- 8. Payment Method Performance View
CREATE OR REPLACE VIEW VW_PAYMENT_ANALYSIS AS
SELECT
    f.PAYMENT_METHOD,
    COUNT(DISTINCT f.TRANSACTION_ID)                            AS TOTAL_ORDERS,
    ROUND(SUM(f.SALES), 2)                                      AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)                                     AS TOTAL_PROFIT,
    ROUND((SUM(f.PROFIT) / NULLIF(SUM(f.SALES), 0)) * 100, 2)   AS PROFIT_MARGIN_PCT,
    ROUND(AVG(f.CUSTOMER_RATING), 2)                            AS AVG_RATING,
    ROUND(AVG(f.RETURN_FLAG) * 100, 2)                          AS RETURN_RATE_PCT
FROM FACT_SALES f
GROUP BY f.PAYMENT_METHOD;

-- 9. Satisfaction & Return Rate View
CREATE OR REPLACE VIEW VW_RETURN_SATISFACTION AS
SELECT
    f.SATISFACTION_LEVEL,
    f.RETURNED,
    COUNT(DISTINCT f.TRANSACTION_ID)                            AS TOTAL_ORDERS,
    ROUND(SUM(f.SALES), 2)                                      AS TOTAL_SALES,
    ROUND(SUM(f.PROFIT), 2)                                     AS TOTAL_PROFIT,
    ROUND(AVG(f.CUSTOMER_RATING), 2)                            AS AVG_RATING
FROM FACT_SALES f
GROUP BY f.SATISFACTION_LEVEL, f.RETURNED;
