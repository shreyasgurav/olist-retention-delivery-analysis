import pandas as pd
import pytest

from olist.rfm import assign_segment, frequency_score, quintile_score, score_rfm, summarise_segments


def test_recency_score_gives_5_to_most_recent():
    s = quintile_score(pd.Series(range(1, 101)), higher_is_better=False)
    assert s.iloc[0] == 5  # 1 day ago
    assert s.iloc[-1] == 1  # 100 days ago
    assert s.value_counts().tolist() == [20] * 5


def test_monetary_score_gives_5_to_biggest_spender():
    s = quintile_score(pd.Series(range(1, 101)), higher_is_better=True)
    assert s.iloc[-1] == 5
    assert s.iloc[0] == 1


def test_frequency_score_caps_at_3():
    assert frequency_score(pd.Series([1, 2, 3, 7])).tolist() == [1, 2, 3, 3]


@pytest.mark.parametrize(
    "r,f,m,expected",
    [
        (5, 2, 1, "Repeat buyers"),
        (2, 3, 5, "Lapsed repeat buyers"),
        (4, 1, 4, "New high spenders"),
        (5, 1, 2, "New low spenders"),
        (3, 1, 5, "Cooling down"),
        (1, 1, 5, "Lost high spenders"),
        (2, 1, 1, "Lost low spenders"),
    ],
)
def test_segment_rule(r, f, m, expected):
    assert assign_segment(r, f, m) == expected


def test_score_and_summary_add_up():
    df = pd.DataFrame({
        "customer_unique_id": [f"c{i}" for i in range(100)],
        "recency_days": list(range(100)),
        "frequency": [1] * 95 + [2] * 5,
        "monetary_brl": [float(i) for i in range(100)],
    })
    scored = score_rfm(df)
    assert {"r_score", "f_score", "m_score", "segment"} <= set(scored.columns)
    summary = summarise_segments(scored)
    assert summary["customers"].sum() == 100
    assert summary["pct_customers"].sum() == pytest.approx(100, abs=0.05)
