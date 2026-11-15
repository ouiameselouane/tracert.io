-- Les actions sont volontairement separees et tracables dans le rapport.
-- @statement
BEGIN
  EXECUTE IMMEDIATE 'CREATE INDEX ix_products_search ON products(category_id, active, price)';
EXCEPTION WHEN OTHERS THEN IF SQLCODE != -955 THEN RAISE; END IF;
END;
-- @statement
BEGIN
  EXECUTE IMMEDIATE 'CREATE INDEX ix_orders_customer_date ON orders(customer_id, order_date DESC)';
EXCEPTION WHEN OTHERS THEN IF SQLCODE != -955 THEN RAISE; END IF;
END;
-- @statement
BEGIN
  EXECUTE IMMEDIATE 'CREATE INDEX ix_order_items_order ON order_items(order_id)';
EXCEPTION WHEN OTHERS THEN IF SQLCODE != -955 THEN RAISE; END IF;
END;
-- @statement
BEGIN
  EXECUTE IMMEDIATE 'CREATE INDEX ix_orders_date_status ON orders(order_date, status)';
EXCEPTION WHEN OTHERS THEN IF SQLCODE != -955 THEN RAISE; END IF;
END;
-- @statement
BEGIN
  DBMS_STATS.GATHER_SCHEMA_STATS(
    ownname          => USER,
    estimate_percent => DBMS_STATS.AUTO_SAMPLE_SIZE,
    method_opt       => 'FOR ALL COLUMNS SIZE AUTO',
    cascade          => TRUE
  );
END;
