from __future__ import annotations

from datetime import datetime, timedelta
from random import Random

from .config import settings

QUERIES = {
    "Q1": """
        SELECT /*+ gather_plan_statistics */ /* LAB_Q1 */ product_id, sku, product_name, price
        FROM products
        WHERE category_id = :category_id AND active = 'Y'
          AND price BETWEEN :min_price AND :max_price
        ORDER BY price, product_id FETCH FIRST 20 ROWS ONLY
    """,
    "Q2": """
        SELECT /*+ gather_plan_statistics */ /* LAB_Q2 */ o.order_id, o.order_date, o.status,
               o.total_amount, COUNT(oi.order_item_id) AS line_count
        FROM orders o JOIN order_items oi ON oi.order_id = o.order_id
        WHERE o.customer_id = :customer_id AND o.order_date >= :from_date
        GROUP BY o.order_id, o.order_date, o.status, o.total_amount
        ORDER BY o.order_date DESC FETCH FIRST 50 ROWS ONLY
    """,
    "Q3": """
        SELECT /*+ gather_plan_statistics */ /* LAB_Q3 */ p.product_id, p.product_name,
               p.price, i.quantity, i.updated_at
        FROM products p JOIN inventory i ON i.product_id = p.product_id
        WHERE p.sku = :sku
    """,
    "Q4": """
        SELECT /*+ gather_plan_statistics */ /* LAB_Q4 */ o.status, TRUNC(o.order_date) AS order_day,
               COUNT(*) AS order_count, SUM(o.total_amount) AS revenue
        FROM orders o WHERE o.order_date >= :from_date
        GROUP BY o.status, TRUNC(o.order_date)
        ORDER BY order_day DESC, o.status
    """,
    "Q5": """
        SELECT /*+ gather_plan_statistics */ /* LAB_Q5 */ quantity
        FROM inventory WHERE product_id = :product_id FOR UPDATE
    """,
}

WEIGHTS = (("Q1", 35), ("Q2", 25), ("Q3", 20), ("Q4", 10), ("Q5", 10))


def params(operation: str, rng: Random) -> dict:
    now = datetime.now()
    if operation == "Q1":
        low = rng.randrange(5, 250)
        return {"category_id": rng.randrange(1, 101), "min_price": low, "max_price": low + 250}
    if operation == "Q2":
        return {"customer_id": rng.randrange(1, settings.customers + 1), "from_date": now - timedelta(days=365)}
    if operation == "Q3":
        return {"sku": "SKU-{0:08d}".format(rng.randrange(1, settings.products + 1))}
    if operation == "Q4":
        return {"from_date": now - timedelta(days=30)}
    if operation == "Q5":
        return {"product_id": rng.randrange(1, settings.products + 1)}
    raise ValueError("Unknown operation: {}".format(operation))


def choose(rng: Random) -> str:
    point = rng.randrange(100)
    cumulative = 0
    for name, weight in WEIGHTS:
        cumulative += weight
        if point < cumulative:
            return name
    return WEIGHTS[-1][0]


def execute(cursor, connection, operation: str, bind_values: dict) -> int:
    cursor.execute(QUERIES[operation], bind_values)
    rows = cursor.fetchall()
    if operation == "Q5":
        if rows and rows[0][0] > 0:
            cursor.execute(
                "UPDATE inventory SET quantity = quantity - 1, updated_at = SYSTIMESTAMP "
                "WHERE product_id = :product_id AND quantity > 0",
                bind_values,
            )
        connection.rollback()  # Mesure le verrouillage sans epuiser le stock.
    return len(rows)
