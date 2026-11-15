from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from .config import ROOT, settings


def change_percent(before: float, after: float) -> float:
    return ((after - before) / before * 100) if before else 0.0


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare two benchmark summaries")
    parser.add_argument("baseline", type=Path)
    parser.add_argument("optimized", type=Path)
    args = parser.parse_args()
    baseline = json.loads(args.baseline.read_text(encoding="utf-8"))
    optimized = json.loads(args.optimized.read_text(encoding="utf-8"))
    comparable_fields = ("seed", "concurrency", "configured_duration_seconds", "dataset")
    mismatches = [
        field for field in comparable_fields if baseline.get(field) != optimized.get(field)
    ]
    if mismatches:
        raise SystemExit(
            "Runs are not comparable; mismatched fields: {}".format(", ".join(mismatches))
        )
    rows = []
    for operation in baseline["operations"]:
        before = baseline["operations"][operation]["p95_ms"]
        after = optimized["operations"][operation]["p95_ms"]
        delta = change_percent(before, after)
        rows.append({
            "operation": operation,
            "baseline_p95_ms": before,
            "optimized_p95_ms": after,
            "change_percent": round(delta, 2),
            "improvement_percent": round(-delta, 2),
        })

    target = next(row for row in rows if row["operation"] == settings.target)
    regressions = [
        row for row in rows
        if row["operation"] != settings.target and row["change_percent"] > settings.regression_limit
    ]
    error_operations = [
        operation for operation, metrics in optimized["operations"].items()
        if metrics["error_rate_percent"] > 0
    ]
    passed = target["improvement_percent"] >= 30 and not regressions and not error_operations
    lines = [
        "# Benchmark comparison", "",
        "| Operation | Baseline p95 (ms) | Optimized p95 (ms) | Change |", "|---|---:|---:|---:|",
    ]
    lines.extend(
        "| {operation} | {baseline_p95_ms:.3f} | {optimized_p95_ms:.3f} | {change_percent:+.2f}% |".format(**row)
        for row in rows
    )
    lines.extend([
        "", "**Acceptance verdict: {}**".format("PASS" if passed else "FAIL"), "",
        "Target {} improvement: {:.2f}% (required: 30%).".format(
            settings.target, target["improvement_percent"]
        ),
        "Guardrail regressions above {:.1f}%: {}.".format(
            settings.regression_limit,
            ", ".join(row["operation"] for row in regressions) or "none",
        ),
        "Operations with errors in optimized run: {}.".format(
            ", ".join(error_operations) or "none"
        ),
    ])
    output_md = ROOT / "results" / "comparison.md"
    output_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    with (ROOT / "results" / "comparison.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
