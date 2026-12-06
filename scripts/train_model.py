"""Train the bad review models and save metrics, importances and test predictions."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd  # noqa: E402

from olist.db import connect, query_file  # noqa: E402
from olist.model.evaluate import score_model  # noqa: E402
from olist.model.features import FEATURE_SETS, time_split  # noqa: E402
from olist.model.train import build_pipeline, fit_and_score, importance, rule_scores  # noqa: E402
from olist.paths import BI_EXPORTS, ROOT, TABLES_DIR  # noqa: E402

RULES = {"at_dispatch": "missed_shipping_limit", "at_delivery": "is_late"}


def main() -> None:
    df = query_file(connect(), ROOT / "sql" / "model" / "bad_review_dataset.sql")
    # DuckDB gives nullable integer types; scikit-learn wants plain floats with NaN
    numeric_cols = sorted({c for num, _ in FEATURE_SETS.values() for c in num})
    df[numeric_cols] = df[numeric_cols].astype("float64")
    for col in {c for _, cat in FEATURE_SETS.values() for c in cat}:
        df[col] = df[col].astype("object").where(df[col].notna(), None)
    train, test = time_split(df)
    print(f"train: {len(train):,} orders, bad rate {train.target.mean():.3f}")
    print(f"test:  {len(test):,} orders, bad rate {test.target.mean():.3f}")

    metrics, importances, preds = [], [], {"order_id": test["order_id"].to_numpy(),
                                           "target": test["target"].to_numpy()}
    for set_name, (numeric, categorical) in FEATURE_SETS.items():
        features = numeric + categorical
        rule = RULES[set_name]
        rule_s = rule_scores(test, rule)
        metrics.append({"feature_set": set_name, **score_model(f"rule: {rule}", test["target"], rule_s)})
        for kind in ["logreg", "gboost"]:
            pipe = build_pipeline(kind, numeric, categorical)
            scores = fit_and_score(pipe, train, test, features)
            preds[f"{set_name}_{kind}"] = scores
            metrics.append({"feature_set": set_name, **score_model(kind, test["target"], scores)})
            if kind == "gboost":
                imp = importance(pipe, test, features)
                imp.insert(0, "feature_set", set_name)
                importances.append(imp)

    m = pd.DataFrame(metrics).round(4)
    m.insert(1, "test_bad_rate", round(test["target"].mean(), 4))
    m.to_csv(TABLES_DIR / "ml_metrics.csv", index=False)
    pd.concat(importances).round(4).to_csv(TABLES_DIR / "ml_permutation_importance.csv", index=False)
    BI_EXPORTS.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(preds).to_parquet(BI_EXPORTS / "ml_test_predictions.parquet", index=False)
    print(m.to_string(index=False))
    print(pd.concat(importances).round(4).to_string(index=False))


if __name__ == "__main__":
    main()
