from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _load_dotenv() -> None:
    path = ROOT / ".env"
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("'\""))


_load_dotenv()


@dataclass(frozen=True)
class Settings:
    dsn: str = os.getenv("DB_DSN", "localhost:1521/FREEPDB1")
    user: str = os.getenv("APP_USER", "ECOMMERCE")
    password: str = os.getenv("APP_PASSWORD", "Ecommerce_Only_2026")
    admin_password: str = os.getenv("ORACLE_PASSWORD", "LocalLab_Only_2026")
    seed: int = int(os.getenv("DATA_SEED", "20261115"))
    customers: int = int(os.getenv("DATA_CUSTOMERS", "50000"))
    products: int = int(os.getenv("DATA_PRODUCTS", "10000"))
    orders: int = int(os.getenv("DATA_ORDERS", "250000"))
    concurrency: int = int(os.getenv("BENCHMARK_CONCURRENCY", "12"))
    duration: int = int(os.getenv("BENCHMARK_DURATION_SECONDS", "120"))
    warmup: int = int(os.getenv("BENCHMARK_WARMUP_SECONDS", "20"))
    target: str = os.getenv("BENCHMARK_TARGET", "Q2").upper()
    regression_limit: float = float(os.getenv("REGRESSION_LIMIT_PERCENT", "10"))


settings = Settings()
