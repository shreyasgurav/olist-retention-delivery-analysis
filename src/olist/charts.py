"""Static charts for the README. Each chart reads one table from outputs/tables/."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from olist.paths import BI_EXPORTS, IMAGES_DIR, TABLES_DIR  # noqa: E402

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": MUTED, "xtick.color": MUTED,
    "ytick.color": MUTED, "axes.titlecolor": TEXT, "axes.titlesize": 12, "axes.titleweight": "bold",
    "axes.titlelocation": "left", "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
    "legend.frameon": False, "figure.dpi": 150, "savefig.bbox": "tight",
})


def _t(name: str) -> pd.DataFrame:
    return pd.read_csv(TABLES_DIR / f"{name}.csv")


def _save(fig, name: str, source: str) -> None:
    # Put the source note under the lowest tick label, so it never overlaps them
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    bottom = min(ax.get_tightbbox(renderer).transformed(fig.transFigure.inverted()).y0 for ax in fig.axes)
    fig.text(0.01, bottom - 0.03, f"Source: outputs/tables/{source}.csv", color=MUTED, fontsize=8, va="top")
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(IMAGES_DIR / f"{name}.png", facecolor="white")
    plt.close(fig)


def retention_curve() -> None:
    d = _t("07_retention_curve").query("months_since_first >= 1 and cohorts_observed >= 3")
    fig, ax = plt.subplots(figsize=(7, 3.6))
    ax.plot(d.months_since_first, d.retention_pct, color=BLUE, lw=2, marker="o", ms=4)
    ax.set_title("Share of customers who buy again N months after their first order")
    ax.set_xlabel("Months since first order")
    ax.set_ylabel("% of cohort active")
    ax.set_ylim(0, 0.6)
    first = d.iloc[0]
    ax.annotate(f"{first.retention_pct:.2f}% in month 1", (first.months_since_first, first.retention_pct),
                xytext=(10, 4), textcoords="offset points", color=TEXT, fontsize=9)
    ax.grid(axis="x", visible=False)
    _save(fig, "retention_curve", "07_retention_curve")


def review_by_delay() -> None:
    d = _t("10_review_by_delay_bucket")
    labels = d.delay_bucket.str.split(". ", n=1).str[1]
    late = d.delay_bucket.str.contains("late")
    fig, ax = plt.subplots(figsize=(7, 3.8))
    bars = ax.bar(labels, d.bad_review_pct, color=[ORANGE if x else BLUE for x in late], width=0.6,
                  edgecolor="white", linewidth=2)
    ax.bar_label(bars, fmt="%.0f%%", color=TEXT, fontsize=9, padding=2)
    ax.set_title("Bad review rate (1 or 2 stars) by delivery timing")
    ax.set_ylabel("% of orders with a bad review")
    ax.tick_params(axis="x", labelrotation=25)
    ax.grid(axis="x", visible=False)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=BLUE, label="On time or early"), Patch(color=ORANGE, label="Late")],
              loc="upper left")
    _save(fig, "review_by_delay", "10_review_by_delay_bucket")


def late_by_state() -> None:
    d = _t("12_late_rate_by_state").sort_values("late_pct")
    fig, ax = plt.subplots(figsize=(6.5, 5.2))
    bars = ax.barh(d.customer_state, d.late_pct, color=BLUE, height=0.6)
    ax.bar_label(bars, fmt="%.1f%%", color=TEXT, fontsize=8, padding=2)
    ax.set_title("Late delivery rate by customer state")
    ax.set_xlabel("% of delivered orders that arrived late (states with 300+ orders)")
    ax.grid(axis="y", visible=False)
    _save(fig, "late_by_state", "12_late_rate_by_state")


def late_by_month() -> None:
    d = _t("11_late_rate_by_month")
    fig, ax = plt.subplots(figsize=(7.5, 3.4))
    ax.plot(d.month, d.late_pct, color=BLUE, lw=2, marker="o", ms=4)
    for m in ["2017-11", "2018-03"]:
        row = d[d.month == m].iloc[0]
        ax.annotate(f"{m}: {row.late_pct:.1f}%", (m, row.late_pct), xytext=(6, 4),
                    textcoords="offset points", color=TEXT, fontsize=9)
    ax.set_title("Late delivery rate by purchase month")
    ax.set_ylabel("% late")
    ax.tick_params(axis="x", labelrotation=60, labelsize=8)
    ax.grid(axis="x", visible=False)
    _save(fig, "late_by_month", "11_late_rate_by_month")


def bad_review_by_basket() -> None:
    d = _t("18_bad_review_by_basket")
    labels = ["One item", "One seller,\n2+ items", "Two or more\nsellers"]
    fig, ax = plt.subplots(figsize=(6, 3.4))
    bars = ax.bar(labels, d.bad_review_pct, color=BLUE, width=0.5)
    ax.bar_label(bars, labels=[f"{p:.1f}%\n({n:,} orders)" for p, n in zip(d.bad_review_pct, d.orders)],
                 color=TEXT, fontsize=9, padding=2)
    ax.set_ylim(0, 60)
    ax.set_title("Bad review rate by basket type")
    ax.set_ylabel("% bad reviews")
    ax.grid(axis="x", visible=False)
    _save(fig, "bad_review_by_basket", "18_bad_review_by_basket")


def rfm_segments() -> None:
    d = _t("rfm_segments").iloc[::-1]
    y = range(len(d))
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.barh([i + 0.18 for i in y], d.pct_customers, height=0.34, color=BLUE, label="% of customers")
    ax.barh([i - 0.18 for i in y], d.pct_revenue, height=0.34, color=AQUA, label="% of revenue")
    ax.set_yticks(list(y), d.segment)
    ax.set_title("RFM segments: share of customers vs share of revenue")
    ax.set_xlabel("%")
    ax.legend(loc="upper right")
    ax.grid(axis="y", visible=False)
    _save(fig, "rfm_segments", "rfm_segments")


def ml_pr_curve() -> None:
    from sklearn.metrics import precision_recall_curve
    p = pd.read_parquet(BI_EXPORTS / "ml_test_predictions.parquet")
    fig, ax = plt.subplots(figsize=(6, 4))
    for col, color, name in [("at_delivery_gboost", BLUE, "At delivery (uses delay)"),
                             ("at_dispatch_gboost", ORANGE, "At dispatch (before delivery)")]:
        prec, rec, _ = precision_recall_curve(p.target, p[col])
        ax.plot(rec, prec, color=color, lw=2, label=name)
    base = p.target.mean()
    ax.axhline(base, color=MUTED, lw=1.2, ls="--", label=f"Random guess ({base:.1%} base rate)")
    ax.set_xlabel("Recall (share of bad reviews caught)")
    ax.set_ylabel("Precision (share of flags that are right)")
    ax.set_title("Bad review model, test set (Apr to Jul 2018)")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.legend(loc="upper right", fontsize=8)
    _save(fig, "ml_pr_curve", "ml_metrics")


def ml_importance() -> None:
    d = _t("ml_permutation_importance").query("feature_set == 'at_dispatch'").head(8).iloc[::-1]
    fig, ax = plt.subplots(figsize=(6, 3.6))
    ax.barh(d.feature, d.pr_auc_drop, color=BLUE, height=0.6, xerr=d["std"], ecolor=MUTED)
    ax.set_title("What drives the at-dispatch model (permutation importance)")
    ax.set_xlabel("Drop in PR-AUC when the column is shuffled")
    ax.grid(axis="y", visible=False)
    _save(fig, "ml_importance_dispatch", "ml_permutation_importance")


ALL = [retention_curve, review_by_delay, late_by_state, late_by_month, bad_review_by_basket,
       rfm_segments, ml_pr_curve, ml_importance]
