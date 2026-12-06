"""Feature lists for the two model versions, and the time-based split."""
import pandas as pd

CATEGORICAL = ["customer_state", "seller_state", "main_category", "main_payment_type"]

AT_ORDER_NUMERIC = [
    "installments", "item_count", "seller_count", "items_value", "freight_value",
    "freight_share", "promised_days", "max_distance_km", "photos_qty",
    "description_length", "total_weight_g",
]
AT_DISPATCH_NUMERIC = AT_ORDER_NUMERIC + ["seller_handling_days", "missed_shipping_limit"]
AT_DELIVERY_NUMERIC = AT_DISPATCH_NUMERIC + ["delivery_days", "delay_days", "is_late"]

FEATURE_SETS = {
    "at_dispatch": (AT_DISPATCH_NUMERIC, CATEGORICAL),
    "at_delivery": (AT_DELIVERY_NUMERIC, CATEGORICAL),
}

# Train on older orders, test on newer ones, like the model would be used in real life.
TEST_START = "2018-04-01"


def time_split(df: pd.DataFrame, date_col: str = "purchase_date", test_start: str = TEST_START):
    """Split rows by date. Rows before test_start go to train, the rest to test."""
    dates = pd.to_datetime(df[date_col])
    cut = pd.Timestamp(test_start)
    train, test = df[dates < cut], df[dates >= cut]
    if train.empty or test.empty:
        raise ValueError("time split produced an empty train or test set")
    return train, test
