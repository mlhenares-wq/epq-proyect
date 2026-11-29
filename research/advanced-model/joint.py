"""Joint (systemic) risk across chokepoints.

Disruptions are not independent: the 2026 Hormuz closure pushed Saudi exports to the Red Sea, where
the Houthis then declared a blockade (July 2026); Bab el-Mandeb and Suez always move together.
The dependence between two chokepoints is estimated from how often their disrupted years coincide
(tetrachoric correlation from the 2x2 table of years, with a 0.5 continuity correction), then used in a
Gaussian copula to simulate joint outcomes and the world's combined loss.
"""
import numpy as np
from math import erf, sqrt


def norm_ppf(p):
    # Acklam's rational approximation to the inverse normal CDF
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02, 1.383577518672690e+02,
         -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02, 6.680131188771972e+01,
         -1.328068115591951e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00, -2.549732539343734e+00,
         4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00, 3.754408661907416e+00]
    p = np.clip(p, 1e-12, 1 - 1e-12)
    q = np.sqrt(-2 * np.log(np.where(p < 0.5, p, 1 - p)))
    x = (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / \
        ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    return np.where(p < 0.5, x, -x)


def tetrachoric(years_a, years_b, start=1950, end=2026):
    A, B = set(years_a), set(years_b)
    if min(len(A), len(B)) < 2:
        return 0.0          # too few disrupted years to estimate any dependence
    n11 = n10 = n01 = n00 = 0.5
    for y in range(start, end + 1):
        a, b = y in A, y in B
        n11 += a and b; n10 += a and not b; n01 += (not a) and b; n00 += (not a) and (not b)
    # Edwards / Yule approximation: rho = cos(pi / (1 + sqrt(OR)))
    OR = (n11 * n00) / (n10 * n01)
    rho = float(np.cos(np.pi / (1 + np.sqrt(OR))))
    k = min(len(A), len(B))
    return rho * k / (k + 3)  # shrink towards 0 when few disrupted years support the estimate


def simulate(probs, corr, n=200000, seed=3):
    """probs: list of marginal disruption probabilities; corr: correlation matrix.
    Returns boolean array n x k of joint outcomes."""
    rng = np.random.default_rng(seed)
    k = len(probs)
    Lc = np.linalg.cholesky(corr + 1e-9 * np.eye(k))
    z = rng.standard_normal((n, k)) @ Lc.T
    thr = norm_ppf(np.array(probs))
    return z < thr
