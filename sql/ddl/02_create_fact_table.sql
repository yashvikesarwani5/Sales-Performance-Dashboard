-- =============================================================================
-- Script: 02_create_fact_table.sql
-- Purpose: Create Central Fact Table FACT_SALES for Sales Performance Dashboard
-- Target RDBMS: Oracle Database (12c / 19c / 21c / 23ai)
-- Grain: 1 row per unique retail transaction (7,000 cleaned rows)
-- =============================================================================

CREATE TABLE FACT_SALES (
    SALES_LINE_KEY      NUMBER(10)          NOT NULL,
    TRANSACTION_ID      VARCHAR2(25 CHAR)   NOT NULL,
    ORDER_DATE_KEY      NUMBER(8)           NOT NULL,
    DELIVERY_DATE_KEY   NUMBER(8)           NOT NULL,
    CUSTOMER_KEY        NUMBER(10)          NOT NULL,
    PRODUCT_KEY         NUMBER(10)          NOT NULL,
    GEOGRAPHY_KEY       NUMBER(10)          NOT NULL,
    CUSTOMER_SEGMENT    VARCHAR2(30 CHAR)   NOT NULL,
    PAYMENT_METHOD      VARCHAR2(30 CHAR)   NOT NULL,
    DELIVERY_MODE       VARCHAR2(20 CHAR)   NOT NULL,
    DELIVERY_DAYS       NUMBER(5)           NOT NULL,
    QUANTITY            NUMBER(10)          NOT NULL,
    UNIT_PRICE          NUMBER(14, 2)       NOT NULL,
    DISCOUNT            NUMBER(6, 4)        NOT NULL,
    DISCOUNT_BAND       VARCHAR2(30 CHAR)   NOT NULL,
    GROSS_SALES         NUMBER(14, 2)       NOT NULL,
    DISCOUNT_AMOUNT     NUMBER(14, 2)       NOT NULL,
    SALES               NUMBER(14, 2)       NOT NULL,
    COST                NUMBER(14, 2)       NOT NULL,
    PROFIT              NUMBER(14, 2)       NOT NULL,
    PROFIT_MARGIN       NUMBER(10, 6)       NOT NULL,
    CUSTOMER_RATING     NUMBER(3, 1)        NOT NULL,
    SATISFACTION_LEVEL  VARCHAR2(15 CHAR)   NOT NULL,
    RETURNED            VARCHAR2(5 CHAR)    NOT NULL,
    RETURN_FLAG         NUMBER(1)           NOT NULL,
    CONSTRAINT PK_FACT_SALES PRIMARY KEY (SALES_LINE_KEY)
);

COMMENT ON TABLE  FACT_SALES IS 'Central retail transaction fact table (7,000 unique transactions)';
COMMENT ON COLUMN FACT_SALES.TRANSACTION_ID IS 'Natural business transaction key (TXNxxxxxx)';
COMMENT ON COLUMN FACT_SALES.ORDER_DATE_KEY IS 'Foreign key to DIM_DATE.DATE_KEY for order placement date';
COMMENT ON COLUMN FACT_SALES.DELIVERY_DATE_KEY IS 'Foreign key to DIM_DATE.DATE_KEY for delivery date';
COMMENT ON COLUMN FACT_SALES.RETURN_FLAG IS 'Binary return indicator (1 = Yes, 0 = No)';
