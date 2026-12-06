"""Train and evaluate the bad review models.

Two models per feature set:
- logistic regression (simple, easy to explain, the baseline)
- histogram gradient boosting (a tree model that handles non-linear effects)
Both use class_weight="balanced" because only about 13% of orders get a bad review.
"""
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler

SEED = 42


def build_pipeline(kind: str, numeric: list[str], categorical: list[str]) -> Pipeline:
    if kind == "logreg":
        pre = ColumnTransformer([
            ("num", Pipeline([("impute", SimpleImputer(strategy="median")),
                              ("scale", StandardScaler())]), numeric),
            ("cat", Pipeline([("impute", SimpleImputer(strategy="constant", fill_value="missing")),
                              ("onehot", OneHotEncoder(handle_unknown="infrequent_if_exist",
                                                       min_frequency=100))]), categorical),
        ])
        clf = LogisticRegression(class_weight="balanced", max_iter=2000)
    elif kind == "gboost":
        pre = ColumnTransformer([
            ("num", "passthrough", numeric),
            ("cat", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1,
                                   encoded_missing_value=-1), categorical),
        ])
        cat_idx = list(range(len(numeric), len(numeric) + len(categorical)))
        clf = HistGradientBoostingClassifier(
            class_weight="balanced", categorical_features=cat_idx, learning_rate=0.05,
            max_iter=300, max_leaf_nodes=31, l2_regularization=1.0, random_state=SEED,
        )
    else:
        raise ValueError(kind)
    return Pipeline([("prep", pre), ("model", clf)])


def fit_and_score(pipe: Pipeline, train: pd.DataFrame, test: pd.DataFrame, features: list[str]):
    pipe.fit(train[features], train["target"])
    return pipe.predict_proba(test[features])[:, 1]


def importance(pipe: Pipeline, test: pd.DataFrame, features: list[str]) -> pd.DataFrame:
    """Permutation importance: how much PR-AUC drops when one column is shuffled."""
    r = permutation_importance(
        pipe, test[features], test["target"], scoring="average_precision",
        n_repeats=5, random_state=SEED, n_jobs=1,
    )
    return (pd.DataFrame({"feature": features, "pr_auc_drop": r.importances_mean,
                          "std": r.importances_std})
            .sort_values("pr_auc_drop", ascending=False))


def rule_scores(test: pd.DataFrame, rule: str) -> np.ndarray:
    """Simple rules to beat. A model is only useful if it does better than these."""
    if rule == "is_late":
        return test["is_late"].to_numpy(dtype=float)
    if rule == "missed_shipping_limit":
        return test["missed_shipping_limit"].fillna(0).to_numpy(dtype=float)
    raise ValueError(rule)
