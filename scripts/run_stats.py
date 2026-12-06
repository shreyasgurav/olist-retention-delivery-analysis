"""Significance tests for the 'late first order vs repeat purchase' question.

Reads the tables made by run_analysis.py and writes outputs/tables/stats_tests.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd  # noqa: E402
from scipy import stats as sps  # noqa: E402

from olist.db import connect  # noqa: E402
from olist.paths import TABLES_DIR  # noqa: E402
from olist.stats import two_proportion_test  # noqa: E402


def main() -> None:
    rows = []

    # 1. Repeat within 180 days: first order late vs on time
    t = pd.read_csv(TABLES_DIR / "16_first_order_late_vs_repeat.csv").set_index("first_order")
    res = two_proportion_test(
        int(t.loc["late", "repeat_customers"]), int(t.loc["late", "customers"]),
        int(t.loc["on_time", "repeat_customers"]), int(t.loc["on_time", "customers"]),
    )
    rows.append({"test": "repeat_180d: late first order vs on time", **res})

    # 2. Bad review rate: late vs on-time delivered orders
    con = connect()
    b = con.sql("""
        select is_late, sum(is_bad_review::int) as bad, count(*) as n
        from marts.fct_orders where is_delivered and has_review group by 1
    """).df().set_index("is_late")
    res = two_proportion_test(int(b.loc[True, "bad"]), int(b.loc[True, "n"]),
                              int(b.loc[False, "bad"]), int(b.loc[False, "n"]))
    rows.append({"test": "bad_review: late vs on time", **res})

    out = pd.DataFrame(rows)
    out.to_csv(TABLES_DIR / "stats_tests.csv", index=False)
    print(out.T.to_string())

    # 3. Chi-square: is repeat rate independent of first-order review score (1 to 5)?
    r = con.sql("""
        with base as (
            select c.customer_unique_id, c.first_order_review_score s, cast(c.first_purchase_at as date) d
            from marts.dim_customers c
            where c.first_purchase_at >= timestamp '2017-01-01' and c.first_purchase_at < timestamp '2018-03-01'
              and c.first_order_delivered and c.first_order_review_score is not null
        )
        select s, sum(rep::int) rep, count(*) - sum(rep::int) no_rep from (
            select s, exists(select 1 from marts.fct_orders o where o.customer_unique_id = b.customer_unique_id
                and o.is_valid_order and o.purchase_date > b.d and o.purchase_date <= b.d + 180) rep
            from base b) group by 1 order by 1
    """).df()
    chi2, p, dof, _ = sps.chi2_contingency(r[["rep", "no_rep"]].to_numpy())
    pd.DataFrame([{"test": "repeat_180d vs first review score (chi-square)", "chi2": chi2, "dof": dof,
                   "p_value": p}]).to_csv(TABLES_DIR / "stats_review_score_chi2.csv", index=False)
    print(f"\nchi-square repeat vs review score: chi2={chi2:.2f}, dof={dof}, p={p:.4f}")


if __name__ == "__main__":
    main()
