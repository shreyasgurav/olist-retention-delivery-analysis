"""Small helper to open the DuckDB warehouse."""
import duckdb

from olist.paths import WAREHOUSE


def connect(read_only: bool = True) -> duckdb.DuckDBPyConnection:
    if not WAREHOUSE.exists():
        raise SystemExit(f"{WAREHOUSE} not found. Run `make warehouse` first.")
    return duckdb.connect(str(WAREHOUSE), read_only=read_only)


def query_file(con: duckdb.DuckDBPyConnection, path) -> "pandas.DataFrame":  # noqa: F821
    return con.sql(path.read_text()).df()
