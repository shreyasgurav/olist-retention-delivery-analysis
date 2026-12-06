"""Load the raw CSV files into DuckDB, one table per file, in the `raw` schema.

No cleaning happens here. Cleaning is done in the dbt staging models,
so every change to the data is written down as SQL.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import duckdb  # noqa: E402

from olist.paths import RAW_DIR, RAW_FILES, WAREHOUSE  # noqa: E402


def main() -> None:
    WAREHOUSE.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(WAREHOUSE))
    con.execute("create schema if not exists raw")
    for file_name, table in RAW_FILES.items():
        path = RAW_DIR / file_name
        if not path.exists():
            raise SystemExit(f"Missing {path}. Run scripts/download_data.py first.")
        # all_varchar keeps the raw layer exactly as the file is. Types are set in staging.
        con.execute(
            f"create or replace table raw.{table} as "
            f"select * from read_csv(?, header = true, all_varchar = true)",
            [str(path)],
        )
        n = con.execute(f"select count(*) from raw.{table}").fetchone()[0]
        print(f"raw.{table}: {n:,} rows")
    con.close()


if __name__ == "__main__":
    main()
