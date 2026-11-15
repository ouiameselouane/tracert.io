-- Chaque bloc est delimite pour permettre une execution idempotente par Python.
-- @statement
BEGIN
  EXECUTE IMMEDIATE 'DROP SEQUENCE order_item_seq';
EXCEPTION WHEN OTHERS THEN IF SQLCODE != -2289 THEN RAISE; END IF;
END;
-- @statement
BEGIN
  EXECUTE IMMEDIATE 'DROP SEQUENCE order_seq';
EXCEPTION WHEN OTHERS THEN IF SQLCODE != -2289 THEN RAISE; END IF;
END;
-- @statement
BEGIN
  EXECUTE IMMEDIATE 'DROP TABLE order_items PURGE';
EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF;
END;
-- @statement
BEGIN
  EXECUTE IMMEDIATE 'DROP TABLE orders PURGE';
EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF;
END;
-- @statement
BEGIN
  EXECUTE IMMEDIATE 'DROP TABLE inventory PURGE';
EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF;
END;
-- @statement
BEGIN
  EXECUTE IMMEDIATE 'DROP TABLE products PURGE';
EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF;
END;
-- @statement
BEGIN
  EXECUTE IMMEDIATE 'DROP TABLE customers PURGE';
EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF;
END;
-- @statement
CREATE TABLE customers (
  customer_id NUMBER(12) NOT NULL,
  email       VARCHAR2(180) NOT NULL,
  region      VARCHAR2(30) NOT NULL,
  created_at  TIMESTAMP NOT NULL,
  CONSTRAINT pk_customers PRIMARY KEY (customer_id),
  CONSTRAINT uq_customers_email UNIQUE (email)
)
-- @statement
CREATE TABLE products (
  product_id   NUMBER(12) NOT NULL,
  sku          VARCHAR2(40) NOT NULL,
  category_id  NUMBER(6) NOT NULL,
  product_name VARCHAR2(160) NOT NULL,
  price        NUMBER(12,2) NOT NULL,
  active       CHAR(1) DEFAULT 'Y' NOT NULL,
  CONSTRAINT pk_products PRIMARY KEY (product_id),
  CONSTRAINT uq_products_sku UNIQUE (sku),
  CONSTRAINT ck_products_active CHECK (active IN ('Y', 'N')),
  CONSTRAINT ck_products_price CHECK (price >= 0)
)
-- @statement
CREATE TABLE inventory (
  product_id NUMBER(12) NOT NULL,
  quantity   NUMBER(10) NOT NULL,
  updated_at TIMESTAMP NOT NULL,
  CONSTRAINT pk_inventory PRIMARY KEY (product_id),
  CONSTRAINT fk_inventory_product FOREIGN KEY (product_id) REFERENCES products(product_id),
  CONSTRAINT ck_inventory_quantity CHECK (quantity >= 0)
)
-- @statement
CREATE TABLE orders (
  order_id     NUMBER(14) NOT NULL,
  customer_id  NUMBER(12) NOT NULL,
  order_date   TIMESTAMP NOT NULL,
  status       VARCHAR2(20) NOT NULL,
  total_amount NUMBER(14,2) NOT NULL,
  CONSTRAINT pk_orders PRIMARY KEY (order_id),
  CONSTRAINT fk_orders_customer FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
  CONSTRAINT ck_orders_status CHECK (status IN ('PENDING','PAID','SHIPPED','CANCELLED'))
)
-- @statement
CREATE TABLE order_items (
  order_item_id NUMBER(16) NOT NULL,
  order_id      NUMBER(14) NOT NULL,
  product_id    NUMBER(12) NOT NULL,
  quantity      NUMBER(6) NOT NULL,
  unit_price    NUMBER(12,2) NOT NULL,
  CONSTRAINT pk_order_items PRIMARY KEY (order_item_id),
  CONSTRAINT fk_items_order FOREIGN KEY (order_id) REFERENCES orders(order_id),
  CONSTRAINT fk_items_product FOREIGN KEY (product_id) REFERENCES products(product_id),
  CONSTRAINT ck_items_quantity CHECK (quantity > 0)
)
-- @statement
CREATE SEQUENCE order_seq START WITH 1000000000 CACHE 1000
-- @statement
CREATE SEQUENCE order_item_seq START WITH 5000000000 CACHE 5000
