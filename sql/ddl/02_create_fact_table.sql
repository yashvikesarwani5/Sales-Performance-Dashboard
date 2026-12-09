-- =============================================================================
-- Script: 02_create_fact_table.sql
-- Purpose: Create Central Fact Table FACT_SALES for Sales Performance Dashboard
-- Target RDBMS: Oracle Database (12c / 19c / 21c / 23ai)
-- Grain: 1 row per order line item (9,993 cleaned rows)
-- =============================================================================

CREATE TABLE FACT_SALES (
    SALES_LINE_KEY  NUMBER(10)          NOT NULL,
    ROW_ID          NUMBER(10)          NOT NULL,
    ORDER_ID        VARCHAR2(25 CHAR)   NOT NULL,
    ORDER_DATE_KEY  NUMBER(8)           NOT NULL,
    SHIP_DATE_KEY   NUMBER(8)           NOT NULL,
    SHIP_MODE       VARCHAR2(30 CHAR)   NOT NULL,
    CUSTOMER_KEY    NUMBER(10)          NOT NULL,
    PRODUCT_KEY     NUMBER(10)          NOT NULL,
    GEOGRAPHY_KEY   NUMBER(10)          NOT NULL,
    SALES           NUMBER(14, 4)       NOT NULL,
    QUANTITY        NUMBER(10)          NOT NULL,
    DISCOUNT        NUMBER(6, 4)        NOT NULL,
    PROFIT          NUMBER(14, 4)       NOT NULL,
    COST_AMOUNT     NUMBER(14, 4)       NOT NULL,
    GROSS_SALES     NUMBER(14, 4)       NOT NULL,
    DISCOUNT_AMOUNT NUMBER(14, 4)       NOT NULL,
    PROFIT_MARGIN   NUMBER(10, 6)       NOT NULL,
    SHIPPING_DAYS   NUMBER(5)           NOT NULL,
    CONSTRAINT PK_FACT_SALES PRIMARY KEY (SALES_LINE_KEY)
);

COMMENT ON TABLE  FACT_SALES IS 'Central sales fact table at order line-item grain (9,993 rows)';
COMMENT ON COLUMN FACT_SALES.SALES_LINE_KEY IS 'Surrogate primary key for each order line';
COMMENT ON COLUMN FACT_SALES.ROW_ID IS 'Original Row ID from Sample - Superstore.csv for audit traceability';
COMMENT ON COLUMN FACT_SALES.ORDER_DATE_KEY IS 'Foreign key to DIM_DATE.DATE_KEY for order placement date';
COMMENT ON COLUMN FACT_SALES.SHIP_DATE_KEY IS 'Foreign key to DIM_DATE.DATE_KEY for shipment date';
COMMENT ON COLUMN FACT_SALES.SALES IS 'Net sales revenue after discount';
COMMENT ON COLUMN FACT_SALES.PROFIT IS 'Net profit (negative indicates loss-making order line)';
