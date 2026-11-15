-- Q1 Recherche catalogue
SELECT /*+ gather_plan_statistics */ /* LAB_Q1 */ product_id, sku, product_name, price
FROM products
WHERE category_id = :category_id AND active = 'Y'
  AND price BETWEEN :min_price AND :max_price
ORDER BY price, product_id
FETCH FIRST 20 ROWS ONLY;

-- Q2 Historique client (scenario cible)
SELECT /*+ gather_plan_statistics */ /* LAB_Q2 */ o.order_id, o.order_date, o.status, o.total_amount,
       COUNT(oi.order_item_id) AS line_count
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.customer_id = :customer_id AND o.order_date >= :from_date
GROUP BY o.order_id, o.order_date, o.status, o.total_amount
ORDER BY o.order_date DESC
FETCH FIRST 50 ROWS ONLY;

-- Q3 Disponibilite par SKU
SELECT /*+ gather_plan_statistics */ /* LAB_Q3 */ p.product_id, p.product_name, p.price, i.quantity, i.updated_at
FROM products p JOIN inventory i ON i.product_id = p.product_id
WHERE p.sku = :sku;

-- Q4 Agregat ventes
SELECT /*+ gather_plan_statistics */ /* LAB_Q4 */ o.status, TRUNC(o.order_date) AS order_day,
       COUNT(*) AS order_count, SUM(o.total_amount) AS revenue
FROM orders o
WHERE o.order_date >= :from_date
GROUP BY o.status, TRUNC(o.order_date)
ORDER BY order_day DESC, o.status;

-- Q5 Reservation : SELECT FOR UPDATE puis UPDATE dans une transaction courte.
SELECT /*+ gather_plan_statistics */ /* LAB_Q5 */ quantity FROM inventory
WHERE product_id = :product_id FOR UPDATE;
UPDATE inventory SET quantity = quantity - :quantity, updated_at = SYSTIMESTAMP
WHERE product_id = :product_id AND quantity >= :quantity;
