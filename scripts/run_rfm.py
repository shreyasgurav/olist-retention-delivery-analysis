"""Score every customer with RFM and save a segment summary.

Writes outputs/tables/rfm_segments.csv (committed) and bi/exports/rfm_customers.parquet (not committed).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from olist.db import connect, query_file  # noqa: E402
from olist.paths import BI_EXPORTS, SQL_DIR, TABLES_DIR  # noqa: E402
from olist.rfm import score_rfm, summarise_segments  # noqa: E402


def main() -> None:
    con = connect()
    base = query_file(con, SQL_DIR / "08_rfm_base.sql").sort_values("customer_unique_id")
    scored = score_rfm(base)
    summary = summarise_segments(scored)
    summary.to_csv(TABLES_DIR / "rfm_segments.csv", index=False)
    BI_EXPORTS.mkdir(parents=True, exist_ok=True)
    scored.to_parquet(BI_EXPORTS / "rfm_customers.parquet", index=False)
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
