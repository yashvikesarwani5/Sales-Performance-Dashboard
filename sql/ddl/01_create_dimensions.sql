-- =============================================================================
-- Script: 01_create_dimensions.sql
-- Purpose: Create Star Schema Dimension Tables for Sales Performance Dashboard
-- Target RDBMS: Oracle Database (12c / 19c / 21c / 23ai)
-- Note: Preserves exact surrogate keys generated in Phase 2 Python ETL.
-- =============================================================================

-- Safe cleanup in reverse dependency order if re-running from scratch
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
-- 1. DIM_CUSTOMER (793 rows)
-- -----------------------------------------------------------------------------
CREATE TABLE DIM_CUSTOMER (
    CUSTOMER_KEY    NUMBER(10)          NOT NULL,
    CUSTOMER_ID     VARCHAR2(20 CHAR)   NOT NULL,
    CUSTOMER_NAME   VARCHAR2(100 CHAR)  NOT NULL,
    SEGMENT         VARCHAR2(30 CHAR)   NOT NULL,
    CONSTRAINT PK_DIM_CUSTOMER PRIMARY KEY (CUSTOMER_KEY)
);

COMMENT ON TABLE  DIM_CUSTOMER IS 'Customer dimension table (1 row per unique customer)';
COMMENT ON COLUMN DIM_CUSTOMER.CUSTOMER_KEY IS 'Surrogate primary key from Phase 2 ETL';
COMMENT ON COLUMN DIM_CUSTOMER.CUSTOMER_ID IS 'Natural business customer identifier';

-- -----------------------------------------------------------------------------
-- 2. DIM_PRODUCT (1,894 rows)
-- Surrogate key resolves the 32 PRODUCT_ID values mapped to multiple names.
-- -----------------------------------------------------------------------------
CREATE TABLE DIM_PRODUCT (
    PRODUCT_KEY     NUMBER(10)          NOT NULL,
    PRODUCT_ID      VARCHAR2(30 CHAR)   NOT NULL,
    CATEGORY        VARCHAR2(50 CHAR)   NOT NULL,
    SUB_CATEGORY    VARCHAR2(50 CHAR)   NOT NULL,
    PRODUCT_NAME    VARCHAR2(200 CHAR)  NOT NULL,
    CONSTRAINT PK_DIM_PRODUCT PRIMARY KEY (PRODUCT_KEY)
);

COMMENT ON TABLE  DIM_PRODUCT IS 'Product dimension table (surrogate PRODUCT_KEY resolves multi-name PRODUCT_IDs)';
COMMENT ON COLUMN DIM_PRODUCT.PRODUCT_KEY IS 'Surrogate primary key from Phase 2 ETL';
COMMENT ON COLUMN DIM_PRODUCT.PRODUCT_ID IS 'Natural Superstore product identifier';

-- -----------------------------------------------------------------------------
-- 3. DIM_GEOGRAPHY (632 rows)
-- POSTAL_CODE stored as VARCHAR2 to preserve leading zeros (e.g., 06824).
-- -----------------------------------------------------------------------------
CREATE TABLE DIM_GEOGRAPHY (
    GEOGRAPHY_KEY   NUMBER(10)          NOT NULL,
    COUNTRY         VARCHAR2(50 CHAR)   NOT NULL,
    REGION          VARCHAR2(30 CHAR)   NOT NULL,
    STATE           VARCHAR2(50 CHAR)   NOT NULL,
    CITY            VARCHAR2(60 CHAR)   NOT NULL,
    POSTAL_CODE     VARCHAR2(10 CHAR)   NOT NULL,
    CONSTRAINT PK_DIM_GEOGRAPHY PRIMARY KEY (GEOGRAPHY_KEY)
);

COMMENT ON TABLE  DIM_GEOGRAPHY IS 'Geography dimension table with zero-padded 5-digit US postal codes';
COMMENT ON COLUMN DIM_GEOGRAPHY.POSTAL_CODE IS 'Zero-padded 5-digit US postal code string';

-- -----------------------------------------------------------------------------
-- 4. DIM_DATE (1,826 rows: 2014-01-01 to 2018-12-31)
-- DATE_KEY uses YYYYMMDD integer convention matching FACT_SALES keys.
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

COMMENT ON TABLE  DIM_DATE IS 'Continuous calendar dimension covering 2014-01-01 through 2018-12-31';
COMMENT ON COLUMN DIM_DATE.DATE_KEY IS 'Integer date key in YYYYMMDD format';
COMMENT ON COLUMN DIM_DATE.DAY_OF_WEEK IS 'ISO day of week (1=Monday .. 7=Sunday)';
COMMENT ON COLUMN DIM_DATE.IS_WEEKEND IS 'Weekend indicator (1=Saturday/Sunday, 0=Weekday)';
