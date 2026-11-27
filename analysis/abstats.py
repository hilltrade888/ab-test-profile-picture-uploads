"""Statistics helpers for the experiment (standard library only)."""
from __future__ import annotations

from math import ceil, sqrt
from statistics import NormalDist

_N = NormalDist()


def sample_size_per_group(p_base: float, p_target: float, alpha: float = 0.05, power: float = 0.8) -> int:
    """Users needed per group for a two-sided two-proportion z-test."""
    if not (0 < p_base < 1 and 0 < p_target < 1) or p_base == p_target:
        raise ValueError("rates must be in (0, 1) and differ")
    z_a = _N.inv_cdf(1 - alpha / 2)
    z_b = _N.inv_cdf(power)
    p_bar = (p_base + p_target) / 2
    num = z_a * sqrt(2 * p_bar * (1 - p_bar)) + z_b * sqrt(p_base * (1 - p_base) + p_target * (1 - p_target))
    return ceil(num ** 2 / (p_target - p_base) ** 2)


def two_proportion_ztest(x_c: int, n_c: int, x_t: int, n_t: int) -> dict:
    """Compare treatment (t) with control (c). Returns lift, z, two-sided p and a 95% CI."""
    if min(n_c, n_t) <= 0:
        raise ValueError("group sizes must be positive")
    p_c, p_t = x_c / n_c, x_t / n_t
    pooled = (x_c + x_t) / (n_c + n_t)
    se_pooled = sqrt(pooled * (1 - pooled) * (1 / n_c + 1 / n_t))
    z = (p_t - p_c) / se_pooled if se_pooled else 0.0
    p_value = 2 * (1 - _N.cdf(abs(z)))
    se = sqrt(p_c * (1 - p_c) / n_c + p_t * (1 - p_t) / n_t)
    diff = p_t - p_c
    return {
        "control_rate": p_c,
        "treatment_rate": p_t,
        "abs_lift": diff,
        "rel_lift": diff / p_c if p_c else float("nan"),
        "z": z,
        "p_value": p_value,
        "ci95": (diff - 1.96 * se, diff + 1.96 * se),
    }


def srm_check(observed: list[int], weights: list[float]) -> float:
    """Sample ratio mismatch: chi-square p-value that counts match the planned split.

    A p-value below 0.001 means the split is broken and results should not be trusted.
    """
    total = sum(observed)
    wsum = sum(weights)
    chi2 = sum((o - total * w / wsum) ** 2 / (total * w / wsum) for o, w in zip(observed, weights))
    dof = len(observed) - 1
    return _chi2_sf(chi2, dof)


def _chi2_sf(x: float, k: int) -> float:
    """Survival function of the chi-square distribution (series for the regularized gamma)."""
    if x <= 0:
        return 1.0
    a, t = k / 2, x / 2
    term = total = 1 / a
    n = 1
    while term > 1e-15 * total and n < 10_000:
        term *= t / (a + n)
        total += term
        n += 1
    from math import exp, lgamma, log
    lower = exp(-t + a * log(t) - lgamma(a)) * total
    return max(0.0, 1 - lower)
