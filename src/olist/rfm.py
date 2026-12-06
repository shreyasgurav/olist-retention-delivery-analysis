"""RFM scoring: recency, frequency, monetary.

Why the rule looks like this:
- Recency and monetary get quintile scores from 1 to 5 (5 = best: most recent, highest spend).
- Frequency cannot be split into quintiles here, because about 98% of customers bought on only
  one day. So frequency is a simple count score: 1 = one purchase day, 2 = two, 3 = three or more.
- Segments are then a small, readable grid. Repeat buyers are kept apart because they are rare
  and the most valuable group to understand.
"""
import pandas as pd

SEGMENT_ORDER = [
    "Repeat buyers",
    "Lapsed repeat buyers",
    "New high spenders",
    "New low spenders",
    "Cooling down",
    "Lost high spenders",
    "Lost low spenders",
]


def quintile_score(values: pd.Series, higher_is_better: bool = True) -> pd.Series:
    """Score values 1 to 5 by quintile. Ties at a cut point go to the same bin."""
    labels = [1, 2, 3, 4, 5] if higher_is_better else [5, 4, 3, 2, 1]
    return pd.qcut(values, q=5, labels=labels).astype(int)


def frequency_score(frequency: pd.Series) -> pd.Series:
    return frequency.clip(upper=3).astype(int)


def assign_segment(r: int, f: int, m: int) -> str:
    if f >= 2:
        return "Repeat buyers" if r >= 3 else "Lapsed repeat buyers"
    if r >= 4:
        return "New high spenders" if m >= 4 else "New low spenders"
    if r == 3:
        return "Cooling down"
    return "Lost high spenders" if m >= 4 else "Lost low spenders"


def score_rfm(df: pd.DataFrame) -> pd.DataFrame:
    """Add r_score, f_score, m_score and segment columns.

    Expects columns: recency_days, frequency, monetary_brl.
    """
    out = df.copy()
    out["r_score"] = quintile_score(out["recency_days"], higher_is_better=False)
    out["f_score"] = frequency_score(out["frequency"])
    out["m_score"] = quintile_score(out["monetary_brl"], higher_is_better=True)
    out["segment"] = [
        assign_segment(r, f, m) for r, f, m in zip(out["r_score"], out["f_score"], out["m_score"])
    ]
    return out


def summarise_segments(scored: pd.DataFrame) -> pd.DataFrame:
    g = scored.groupby("segment").agg(
        customers=("customer_unique_id", "count"),
        revenue_brl=("monetary_brl", "sum"),
        avg_recency_days=("recency_days", "mean"),
        avg_spend_brl=("monetary_brl", "mean"),
    )
    g["pct_customers"] = 100 * g["customers"] / g["customers"].sum()
    g["pct_revenue"] = 100 * g["revenue_brl"] / g["revenue_brl"].sum()
    g = g.reindex([s for s in SEGMENT_ORDER if s in g.index]).reset_index()
    return g.round(2)
