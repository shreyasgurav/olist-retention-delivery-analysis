import numpy as np
import pandas as pd
import pytest

from olist.model.evaluate import top_k_metrics
from olist.model.features import FEATURE_SETS, time_split


def test_time_split_has_no_overlap():
    df = pd.DataFrame({"purchase_date": pd.date_range("2018-03-25", periods=14, freq="D"), "x": range(14)})
    train, test = time_split(df, test_start="2018-04-01")
    assert train["purchase_date"].max() < pd.Timestamp("2018-04-01")
    assert test["purchase_date"].min() >= pd.Timestamp("2018-04-01")
    assert len(train) + len(test) == len(df)


def test_time_split_rejects_empty_side():
    df = pd.DataFrame({"purchase_date": pd.date_range("2018-01-01", periods=5, freq="D")})
    with pytest.raises(ValueError):
        time_split(df, test_start="2019-01-01")


def test_top_k_perfect_scores():
    y = np.array([1, 1, 0, 0, 0, 0, 0, 0, 0, 0])
    s = np.array([0.9, 0.8, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1])
    m = top_k_metrics(y, s, share=0.2)
    assert m["precision_top20pct"] == 1.0
    assert m["recall_top20pct"] == 1.0


def test_top_k_random_scores_near_base_rate():
    rng = np.random.default_rng(0)
    y = rng.random(20000) < 0.1
    m = top_k_metrics(y.astype(int), rng.random(20000), share=0.1)
    assert m["precision_top10pct"] == pytest.approx(0.1, abs=0.02)


def test_dispatch_features_do_not_use_delivery_information():
    numeric, _ = FEATURE_SETS["at_dispatch"]
    for leak in ["delivery_days", "delay_days", "is_late"]:
        assert leak not in numeric
