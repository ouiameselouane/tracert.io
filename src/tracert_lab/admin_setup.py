from __future__ import annotations

import re

import oracledb

from .config import settings

CATALOG_OBJECTS = (
    "V_$SESSION",
    "V_$SQL",
    "V_$SQL_PLAN",
    "V_$SQL_PLAN_STATISTICS_ALL",
)


def main() -> None:
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_$#]{0,127}", settings.user):
        raise SystemExit("APP_USER is not a safe Oracle identifier")
    connection = oracledb.connect(
        user="SYS",
        password=settings.admin_password,
        dsn=settings.dsn,
        mode=oracledb.AUTH_MODE_SYSDBA,
    )
    try:
        with connection.cursor() as cursor:
            for object_name in CATALOG_OBJECTS:
                cursor.execute("GRANT SELECT ON SYS.{} TO {}".format(object_name, settings.user))
                print("Granted SELECT on {} to {}".format(object_name, settings.user))
    finally:
        connection.close()


if __name__ == "__main__":
    main()
