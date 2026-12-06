"""Simple, explainable statistics used in the analysis."""
from math import sqrt

from scipy import stats


def two_proportion_test(x1: int, n1: int, x2: int, n2: int, alpha: float = 0.05) -> dict:
    """Compare two rates, for example repeat rate of group 1 vs group 2.

    x = number of "successes", n = group size.
    The z-test uses the pooled rate (this assumes no difference, which is the null hypothesis).
    The confidence interval for the difference uses the unpooled standard error.
    """
    if min(n1, n2) <= 0:
        raise ValueError("group sizes must be positive")
    if not (0 <= x1 <= n1 and 0 <= x2 <= n2):
        raise ValueError("successes must be between 0 and the group size")

    p1, p2 = x1 / n1, x2 / n2
    diff = p1 - p2
    pooled = (x1 + x2) / (n1 + n2)
    se_pooled = sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2))
    z = diff / se_pooled if se_pooled > 0 else 0.0
    p_value = 2 * (1 - stats.norm.cdf(abs(z)))

    se = sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    z_crit = stats.norm.ppf(1 - alpha / 2)

    # Chi-square on the 2x2 table as a cross-check (no continuity correction, so it matches z squared)
    table = [[x1, n1 - x1], [x2, n2 - x2]]
    chi2, chi2_p, _, _ = stats.chi2_contingency(table, correction=False)

    return {
        "rate_1": p1,
        "rate_2": p2,
        "diff": diff,
        "relative_change": diff / p2 if p2 > 0 else float("nan"),
        "z": z,
        "p_value": p_value,
        "ci_low": diff - z_crit * se,
        "ci_high": diff + z_crit * se,
        "chi2": chi2,
        "chi2_p_value": chi2_p,
        "significant": p_value < alpha,
    }
