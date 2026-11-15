from __future__ import annotations

import argparse
import random

from .config import ROOT, settings
from .db import connect
from .queries import QUERIES, params


def main() -> None:
    parser = argparse.ArgumentParser(description="Capture actual DBMS_XPLAN plans")
    parser.add_argument("--phase", required=True)
    args = parser.parse_args()
    if not args.phase.replace("-", "").replace("_", "").isalnum():
        parser.error("phase contains unsafe characters")
    output = ROOT / "results" / "plans" / args.phase
    output.mkdir(parents=True, exist_ok=True)
    rng = random.Random(settings.seed)

    with connect() as connection:
        cursor = connection.cursor()
        for operation in QUERIES:
            bind_values = params(operation, rng)
            cursor.execute(QUERIES[operation], bind_values)
            cursor.fetchall()
            if operation == "Q5":
                connection.rollback()
            cursor.execute(
                "SELECT plan_table_output FROM TABLE(DBMS_XPLAN.DISPLAY_CURSOR(NULL, NULL, "
                "'ALLSTATS LAST +PREDICATE +ALIAS +OUTLINE'))"
            )
            plan = "\n".join(row[0] for row in cursor)
            (output / "{}.txt".format(operation.lower())).write_text(plan + "\n", encoding="utf-8")
            if (
                "no SELECT privilege" in plan
                or "Plan hash value" not in plan
                or "A-Rows" not in plan
            ):
                raise RuntimeError(
                    "DBMS_XPLAN did not return a usable plan for {}: {}".format(
                        operation, plan.splitlines()[0] if plan else "empty output"
                    )
                )
            print("Captured {}".format(operation))


if __name__ == "__main__":
    main()
