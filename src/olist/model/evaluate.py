"""Metrics that match how operations would use the model."""
import numpy as np
from sklearn.metrics import average_precision_score, precision_score, recall_score, roc_auc_score


def top_k_metrics(y_true, scores, share: float = 0.10) -> dict:
    """If the team can only check the riskiest `share` of orders, how well does that list do?

    precision = share of flagged orders that really got a bad review
    recall    = share of all bad reviews that were in the flagged list
    """
    y_true = np.asarray(y_true)
    scores = np.asarray(scores, dtype=float)
    k = max(1, int(round(share * len(scores))))
    # stable sort so ties are broken the same way every run
    top = np.argsort(-scores, kind="stable")[:k]
    flagged = np.zeros(len(scores), dtype=bool)
    flagged[top] = True
    hits = y_true[flagged].sum()
    return {
        f"precision_top{int(share * 100)}pct": hits / k,
        f"recall_top{int(share * 100)}pct": hits / max(1, y_true.sum()),
    }


def score_model(name: str, y_true, scores, threshold: float = 0.5) -> dict:
    preds = (np.asarray(scores) >= threshold).astype(int)
    return {
        "model": name,
        "pr_auc": average_precision_score(y_true, scores),
        "roc_auc": roc_auc_score(y_true, scores),
        "precision_at_0.5": precision_score(y_true, preds, zero_division=0),
        "recall_at_0.5": recall_score(y_true, preds, zero_division=0),
        **top_k_metrics(y_true, scores, 0.10),
    }
