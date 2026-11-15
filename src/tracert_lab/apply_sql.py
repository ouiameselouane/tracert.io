from __future__ import annotations

import argparse
from pathlib import Path

from .db import connect, run_script


def main() -> None:
    parser = argparse.ArgumentParser(description="Execute a marker-delimited lab SQL file")
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    with connect() as connection:
        run_script(connection, args.path)
    print("Applied {}".format(args.path))


if __name__ == "__main__":
    main()
