from __future__ import annotations

import argparse
import csv
import json
import math
import random
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean
from typing import Dict, List, Tuple

from .config import ROOT, settings
from .db import connect
from .queries import choose, execute, params

Measurement = Tuple[str, float, bool, str]


def percentile(values: List[float], percent: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    rank = max(0, math.ceil(percent * len(ordered)) - 1)
    return ordered[rank]


def worker(worker_id: int, deadline: float, measured: bool) -> List[Measurement]:
    rng = random.Random(settings.seed + worker_id + (100000 if measured else 0))
    measurements: List[Measurement] = []
    with connect() as connection:
        cursor = connection.cursor()
        while time.monotonic() < deadline:
            operation = choose(rng)
            bind_values = params(operation, rng)
            started = time.perf_counter()
            try:
                execute(cursor, connection, operation, bind_values)
                success, error = True, ""
            except Exception as exc:  # The error rate is itself a benchmark result.
                connection.rollback()
                success, error = False, "{}: {}".format(type(exc).__name__, exc)
            elapsed_ms = (time.perf_counter() - started) * 1000
            if measured:
                measurements.append((operation, elapsed_ms, success, error[:300]))
    return measurements


def run_phase(seconds: int, measured: bool) -> List[Measurement]:
    deadline = time.monotonic() + seconds
    with ThreadPoolExecutor(max_workers=settings.concurrency) as pool:
        futures = [pool.submit(worker, i, deadline, measured) for i in range(settings.concurrency)]
    return [row for future in futures for row in future.result()]


def git_revision() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"], cwd=str(ROOT), text=True
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def summarize(rows: List[Measurement], duration: int) -> Dict[str, dict]:
    result: Dict[str, dict] = {}
    for operation in ("Q1", "Q2", "Q3", "Q4", "Q5"):
        selected = [row for row in rows if row[0] == operation]
        successes = [row[1] for row in selected if row[2]]
        errors = [row for row in selected if not row[2]]
        result[operation] = {
            "requests": len(selected),
            "errors": len(errors),
            "error_rate_percent": round(100 * len(errors) / len(selected), 3) if selected else 0,
            "mean_ms": round(mean(successes), 3) if successes else 0,
            "p50_ms": round(percentile(successes, 0.50), 3),
            "p95_ms": round(percentile(successes, 0.95), 3),
            "p99_ms": round(percentile(successes, 0.99), 3),
            "throughput_rps": round(len(successes) / duration, 3),
            "sample_error": errors[0][3] if errors else "",
        }
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the repeatable mixed Oracle workload")
    parser.add_argument("--label", required=True, help="Safe output label, e.g. baseline")
    args = parser.parse_args()
    if not args.label.replace("-", "").replace("_", "").isalnum():
        parser.error("label must contain only letters, digits, '-' or '_'")

    print("Warm-up: {}s with {} workers".format(settings.warmup, settings.concurrency))
    run_phase(settings.warmup, measured=False)
    print("Measurement: {}s".format(settings.duration))
    started = time.monotonic()
    rows = run_phase(settings.duration, measured=True)
    actual_duration = time.monotonic() - started
    operations = summarize(rows, settings.duration)

    output = ROOT / "results" / args.label
    output.mkdir(parents=True, exist_ok=True)
    payload = {
        "label": args.label,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "git_revision": git_revision(),
        "seed": settings.seed,
        "concurrency": settings.concurrency,
        "warmup_seconds": settings.warmup,
        "configured_duration_seconds": settings.duration,
        "actual_duration_seconds": round(actual_duration, 3),
        "target_operation": settings.target,
        "dataset": {
            "customers": settings.customers,
            "products": settings.products,
            "orders": settings.orders,
        },
        "operations": operations,
    }
    (output / "summary.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    with (output / "requests.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["operation"] + list(next(iter(operations.values())).keys()))
        writer.writeheader()
        for operation, metrics in operations.items():
            writer.writerow({"operation": operation, **metrics})
    print(json.dumps(operations, indent=2))
    print("Wrote {}".format(output))


if __name__ == "__main__":
    main()
