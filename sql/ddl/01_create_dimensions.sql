-- =============================================================================
-- Script: 01_create_dimensions.sql
-- Purpose: Create Star Schema Dimension Tables for Sales Performance Dashboard
-- Target RDBMS: Oracle Database (12c / 19c / 21c / 23ai)
-- Source Dataset: retail_customer_sales_dataset.csv (cleaned via Python ETL)
-- =============================================================================

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE FACT_SALES CASCADE CONSTRAINTS';
EXCEPTION
    WHEN OTHERS THEN
        IF SQLCODE != -942 THEN RAISE; END IF;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE DIM_CUSTOMER CASCADE CONSTRAINTS';
EXCEPTION
    WHEN OTHERS THEN
        IF SQLCODE != -942 THEN RAISE; END IF;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE DIM_PRODUCT CASCADE CONSTRAINTS';
EXCEPTION
    WHEN OTHERS THEN
        IF SQLCODE != -942 THEN RAISE; END IF;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE DIM_GEOGRAPHY CASCADE CONSTRAINTS';
EXCEPTION
    WHEN OTHERS THEN
        IF SQLCODE != -942 THEN RAISE; END IF;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE DIM_DATE CASCADE CONSTRAINTS';
EXCEPTION
    WHEN OTHERS THEN
        IF SQLCODE != -942 THEN RAISE; END IF;
END;
/

-- -----------------------------------------------------------------------------
-- 1. DIM_CUSTOMER (1,576 rows)
-- -----------------------------------------------------------------------------
CREATE TABLE DIM_CUSTOMER (
    CUSTOMER_KEY    NUMBER(10)          NOT NULL,
    CUSTOMER_ID     VARCHAR2(20 CHAR)   NOT NULL,
    GENDER          VARCHAR2(10 CHAR)   NOT NULL,
    AGE             NUMBER(3)           NOT NULL,
    INCOME          NUMBER(12, 2)       NOT NULL,
    AGE_GROUP       VARCHAR2(15 CHAR)   NOT NULL,
    INCOME_BRACKET  VARCHAR2(20 CHAR)   NOT NULL,
    CONSTRAINT PK_DIM_CUSTOMER PRIMARY KEY (CUSTOMER_KEY)
);

COMMENT ON TABLE  DIM_CUSTOMER IS 'Customer demographic dimension (1,576 unique customers)';
COMMENT ON COLUMN DIM_CUSTOMER.CUSTOMER_KEY IS 'Surrogate primary key from Python ETL';
COMMENT ON COLUMN DIM_CUSTOMER.CUSTOMER_ID IS 'Natural business customer identifier (CUSTxxxxx)';

-- -----------------------------------------------------------------------------
-- 2. DIM_PRODUCT (25 rows across 5 product categories)
-- -----------------------------------------------------------------------------
CREATE TABLE DIM_PRODUCT (
    PRODUCT_KEY       NUMBER(10)          NOT NULL,
    PRODUCT_CATEGORY  VARCHAR2(40 CHAR)   NOT NULL,
    PRODUCT_NAME      VARCHAR2(120 CHAR)  NOT NULL,
    CONSTRAINT PK_DIM_PRODUCT PRIMARY KEY (PRODUCT_KEY)
);

COMMENT ON TABLE  DIM_PRODUCT IS 'Product catalog dimension (25 products across 5 categories)';
COMMENT ON COLUMN DIM_PRODUCT.PRODUCT_KEY IS 'Surrogate primary key from Python ETL';

-- -----------------------------------------------------------------------------
-- 3. DIM_GEOGRAPHY (48 rows across 16 Indian states and 4 regions)
-- -----------------------------------------------------------------------------
CREATE TABLE DIM_GEOGRAPHY (
    GEOGRAPHY_KEY   NUMBER(10)          NOT NULL,
    COUNTRY         VARCHAR2(40 CHAR)   NOT NULL,
    REGION          VARCHAR2(20 CHAR)   NOT NULL,
    STATE           VARCHAR2(50 CHAR)   NOT NULL,
    CITY            VARCHAR2(60 CHAR)   NOT NULL,
    CONSTRAINT PK_DIM_GEOGRAPHY PRIMARY KEY (GEOGRAPHY_KEY)
);

COMMENT ON TABLE  DIM_GEOGRAPHY IS 'Geography hierarchy dimension (Country > Region > State > City)';

-- -----------------------------------------------------------------------------
-- 4. DIM_DATE (1,096 rows: 2023-01-01 to 2025-12-31)
-- -----------------------------------------------------------------------------
CREATE TABLE DIM_DATE (
    DATE_KEY        NUMBER(8)           NOT NULL,
    FULL_DATE       DATE                NOT NULL,
    YEAR            NUMBER(4)           NOT NULL,
    QUARTER         NUMBER(1)           NOT NULL,
    QUARTER_NAME    VARCHAR2(4 CHAR)    NOT NULL,
    MONTH_NUM       NUMBER(2)           NOT NULL,
    MONTH_NAME      VARCHAR2(15 CHAR)   NOT NULL,
    MONTH_SHORT     VARCHAR2(3 CHAR)    NOT NULL,
    YEAR_MONTH      VARCHAR2(7 CHAR)    NOT NULL,
    DAY_OF_MONTH    NUMBER(2)           NOT NULL,
    DAY_OF_WEEK     NUMBER(1)           NOT NULL,
    DAY_NAME        VARCHAR2(15 CHAR)   NOT NULL,
    IS_WEEKEND      NUMBER(1)           NOT NULL,
    CONSTRAINT PK_DIM_DATE PRIMARY KEY (DATE_KEY)
);

COMMENT ON TABLE  DIM_DATE IS 'Continuous calendar dimension covering 2023-01-01 through 2025-12-31';
COMMENT ON COLUMN DIM_DATE.DATE_KEY IS 'Integer date key in YYYYMMDD format';
