from __future__ import annotations

import random
import time

from locust import User, between, task

from src.tracert_lab.config import settings
from src.tracert_lab.db import connect
from src.tracert_lab.queries import execute, params


class OracleShopper(User):
    """Interactive alternative to the fixed-duration benchmark runner."""

    wait_time = between(0.05, 0.25)

    def on_start(self):
        self.connection = connect()
        self.cursor = self.connection.cursor()
        self.rng = random.Random(settings.seed + id(self))

    def on_stop(self):
        self.cursor.close()
        self.connection.close()

    def measured(self, operation):
        started = time.perf_counter()
        try:
            row_count = execute(
                self.cursor, self.connection, operation, params(operation, self.rng)
            )
            self.environment.events.request.fire(
                request_type="ORACLE",
                name=operation,
                response_time=(time.perf_counter() - started) * 1000,
                response_length=row_count,
                exception=None,
            )
        except Exception as exc:
            self.connection.rollback()
            self.environment.events.request.fire(
                request_type="ORACLE",
                name=operation,
                response_time=(time.perf_counter() - started) * 1000,
                response_length=0,
                exception=exc,
            )

    @task(35)
    def product_search(self):
        self.measured("Q1")

    @task(25)
    def order_history(self):
        self.measured("Q2")

    @task(20)
    def stock_lookup(self):
        self.measured("Q3")

    @task(10)
    def sales_dashboard(self):
        self.measured("Q4")

    @task(10)
    def reserve_stock(self):
        self.measured("Q5")
