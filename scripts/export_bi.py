"""Export clean tables for the dashboard into bi/exports/ (CSV, one file per table).

These files are not committed. Run `make bi` to rebuild them.
See bi/data_model.md for how the tables join.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd  # noqa: E402

from olist.db import connect, query_file  # noqa: E402
from olist.paths import BI_EXPORTS, SQL_DIR  # noqa: E402

QUERIES = {
    "fct_orders": """
        select * exclude (customer_id, customer_city, customer_zip_prefix, review_created_at)
        from marts.fct_orders""",
    "fct_order_items": "select * from marts.fct_order_items",
    "dim_customers": "select * from marts.dim_customers",
    "dim_products": "select product_id, category, photos_qty, weight_g from marts.dim_products",
    "dim_date": "select * from marts.dim_date",
}


def main() -> None:
    BI_EXPORTS.mkdir(parents=True, exist_ok=True)
    con = connect()
    for name, sql in QUERIES.items():
        df = con.sql(sql).df()
        if name == "dim_customers":
            rfm = pd.read_parquet(BI_EXPORTS / "rfm_customers.parquet")[
                ["customer_unique_id", "r_score", "f_score", "m_score", "segment"]]
            df = df.merge(rfm, on="customer_unique_id", how="left")
        df.to_csv(BI_EXPORTS / f"{name}.csv", index=False)
        print(f"{name}: {len(df):,} rows")

    # Sellers: dimension plus the scorecard flag (sellers below 30 delivered orders get 'not_rated')
    sellers = con.sql("select seller_id, state, city from marts.dim_sellers").df()
    card = query_file(con, SQL_DIR / "14_seller_scorecard.sql")[
        ["seller_id", "revenue_brl", "late_pct", "avg_review", "cancel_pct", "seller_flag"]]
    sellers = sellers.merge(card, on="seller_id", how="left")
    sellers["seller_flag"] = sellers["seller_flag"].fillna("not_rated")
    sellers.to_csv(BI_EXPORTS / "dim_sellers.csv", index=False)
    print(f"dim_sellers: {len(sellers):,} rows")

    cohort = query_file(con, SQL_DIR / "06_cohort_retention.sql")
    cohort.to_csv(BI_EXPORTS / "cohort_retention.csv", index=False)
    print(f"cohort_retention: {len(cohort):,} rows")


def make_workbook() -> None:
    """One Excel file with one sheet per table, for Power BI in the browser.

    The browser version turns each uploaded CSV into a separate dataset that cannot be joined.
    An Excel file with several sheets becomes ONE dataset, so relationships can be added.
    """
    path = BI_EXPORTS / "olist_dashboard.xlsx"
    with pd.ExcelWriter(path, engine="xlsxwriter") as xl:
        for name in ["fct_orders", "fct_order_items", "dim_customers", "dim_sellers",
                     "dim_products", "dim_date", "cohort_retention"]:
            df = pd.read_csv(BI_EXPORTS / f"{name}.csv")
            for col in df.columns:
                if col.endswith("_at") or col in ("purchase_date", "purchase_month", "cohort_month", "date_day", "month_start"):
                    df[col] = pd.to_datetime(df[col], errors="coerce")
            df.to_excel(xl, sheet_name=name, index=False)
    print(f"workbook: {path.name}, {path.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
    make_workbook()
