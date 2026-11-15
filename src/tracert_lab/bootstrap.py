from __future__ import annotations

import random
import time
from datetime import datetime, timedelta
from decimal import Decimal

from .config import ROOT, settings
from .db import connect, run_script

BATCH = 5000
REGIONS = ("NORTH", "SOUTH", "EAST", "WEST", "CENTRAL")
STATUSES = ("PENDING", "PAID", "SHIPPED", "CANCELLED")


def chunks(start: int, end: int, size: int = BATCH):
    for first in range(start, end + 1, size):
        yield range(first, min(first + size, end + 1))


def main() -> None:
    rng = random.Random(settings.seed)
    started = time.monotonic()
    print("Recreating schema...")
    with connect() as connection:
        run_script(connection, ROOT / "sql" / "00_schema.sql")
        cursor = connection.cursor()

        print("Loading {:,} customers...".format(settings.customers))
        sql = "INSERT INTO customers VALUES (:1,:2,:3,:4)"
        for ids in chunks(1, settings.customers):
            rows = [
                (i, "customer{:08d}@example.test".format(i), REGIONS[i % len(REGIONS)],
                 datetime.now() - timedelta(days=rng.randrange(30, 1460)))
                for i in ids
            ]
            cursor.executemany(sql, rows)
            connection.commit()

        print("Loading {:,} products and inventory...".format(settings.products))
        product_sql = "INSERT INTO products VALUES (:1,:2,:3,:4,:5,:6)"
        inventory_sql = "INSERT INTO inventory VALUES (:1,:2,:3)"
        for ids in chunks(1, settings.products):
            product_rows = []
            inventory_rows = []
            for i in ids:
                price = Decimal(rng.randrange(500, 500000)) / Decimal(100)
                product_rows.append((i, "SKU-{:08d}".format(i), (i % 100) + 1,
                                     "Product {:08d}".format(i), price,
                                     "N" if i % 41 == 0 else "Y"))
                inventory_rows.append((i, rng.randrange(20, 1000), datetime.now()))
            cursor.executemany(product_sql, product_rows)
            cursor.executemany(inventory_sql, inventory_rows)
            connection.commit()

        print("Loading {:,} orders and line items...".format(settings.orders))
        order_sql = "INSERT INTO orders VALUES (:1,:2,:3,:4,:5)"
        item_sql = "INSERT INTO order_items VALUES (:1,:2,:3,:4,:5)"
        item_id = 1
        for ids in chunks(1, settings.orders, 2000):
            order_rows = []
            item_rows = []
            for order_id in ids:
                order_date = datetime.now() - timedelta(
                    days=rng.randrange(0, 731), seconds=rng.randrange(0, 86400)
                )
                line_count = rng.randrange(1, 6)
                total = Decimal("0")
                local_items = []
                for _ in range(line_count):
                    product_id = rng.randrange(1, settings.products + 1)
                    quantity = rng.randrange(1, 5)
                    price = Decimal(rng.randrange(500, 500000)) / Decimal(100)
                    total += price * quantity
                    local_items.append((item_id, order_id, product_id, quantity, price))
                    item_id += 1
                order_rows.append((order_id, rng.randrange(1, settings.customers + 1),
                                   order_date, STATUSES[rng.randrange(len(STATUSES))], total))
                item_rows.extend(local_items)
            cursor.executemany(order_sql, order_rows)
            cursor.executemany(item_sql, item_rows)
            connection.commit()

        print("Gathering optimizer statistics...")
        run_script(connection, ROOT / "sql" / "10_statistics.sql")
    print("Bootstrap complete in {:.1f}s".format(time.monotonic() - started))


if __name__ == "__main__":
    main()
