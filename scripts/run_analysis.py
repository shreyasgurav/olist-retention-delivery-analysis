"""Run every SQL file in sql/analysis/ and save the result to outputs/tables/<file name>.csv.

Per-customer files (too big to commit) are skipped here and used by other scripts instead.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from olist.db import connect, query_file  # noqa: E402
from olist.paths import SQL_DIR, TABLES_DIR  # noqa: E402

PER_CUSTOMER = {"08_rfm_base"}


def main() -> None:
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    con = connect()
    for path in sorted(SQL_DIR.glob("*.sql")):
        if path.stem in PER_CUSTOMER:
            continue
        df = query_file(con, path)
        df.to_csv(TABLES_DIR / f"{path.stem}.csv", index=False)
        print(f"{path.stem}: {len(df)} rows")


if __name__ == "__main__":
    main()
