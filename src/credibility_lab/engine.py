"""Exact Nonparametric Empirical Bayes Buhlmann-Straub Credibility Engine."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class RiskGroup:
    """Historical claim-loss and exposure experience for one policyholder / risk class."""

    group_id: str
    exposures: list[float]  # e.g., earned vehicle-years per period
    losses: list[float]     # total incurred loss per period


@dataclass(frozen=True)
class GroupCredibilityResult:
    """Credibility-weighted pure premium rate for one group."""

    group_id: str
    total_exposure: float
    raw_pure_premium: float
    credibility_z: float
    credibility_premium: float
    shrinkage_delta: float


@dataclass(frozen=True)
class BuhlmannStraubReport:
    """Full Empirical Bayes variance-component and credibility renewal output."""

    collective_mean_mu: float
    epv_v_hat: float        # Expected value of Process Variance (within-group variance)
    vhm_a_hat: float        # Variance of Hypothetical Means (between-group variance)
    buhlmann_k: float       # k = v / a
    results: list[GroupCredibilityResult]


def limited_fluctuation_full_credibility_n(confidence_z: float = 1.96, tolerance_k: float = 0.05, cv_severity: float = 0.0) -> float:
    """Classical Limited Fluctuation full-credibility standard n_F = (z/k)^2 * (1 + CV_S^2)."""
    if confidence_z <= 0 or tolerance_k <= 0 or cv_severity < 0:
        raise ValueError("z and k must be positive and cv_severity >= 0.")
    return ((confidence_z / tolerance_k) ** 2) * (1.0 + cv_severity * cv_severity)


def fit_buhlmann_straub(groups: list[RiskGroup]) -> BuhlmannStraubReport:
    """Compute exact nonparametric Empirical Bayes Buhlmann-Straub structural parameters (mu, v, a, k)."""
    if len(groups) < 2:
        raise ValueError("At least 2 risk groups are required for Empirical Bayes credibility.")

    m_i: list[float] = []
    x_bar_i: list[float] = []
    n_i: list[int] = []
    for g in groups:
        if len(g.exposures) != len(g.losses) or len(g.exposures) < 2:
            raise ValueError(f"Group {g.group_id} must have >= 2 periods of matching exposures and losses.")
        if any(e <= 0 for e in g.exposures):
            raise ValueError(f"Group {g.group_id} exposures must be strictly positive.")
        tot_m = sum(g.exposures)
        tot_l = sum(g.losses)
        m_i.append(tot_m)
        x_bar_i.append(tot_l / tot_m)
        n_i.append(len(g.exposures))

    m_total = sum(m_i)
    mu_hat = sum(m * xb for m, xb in zip(m_i, x_bar_i)) / m_total

    # Within-group EPV estimator: v_hat
    epv_num = 0.0
    epv_den = 0.0
    for g, xb in zip(groups, x_bar_i):
        for e, loss in zip(g.exposures, g.losses):
            rate = loss / e
            epv_num += e * ((rate - xb) ** 2)
        epv_den += len(g.exposures) - 1
    v_hat = epv_num / epv_den

    # Between-group VHM estimator: a_hat
    r = len(groups)
    ss_between = sum(m * ((xb - mu_hat) ** 2) for m, xb in zip(m_i, x_bar_i))
    c_denom = m_total - sum(m * m for m in m_i) / m_total
    a_raw = (ss_between - (r - 1) * v_hat) / max(c_denom, 1e-12)
    a_hat = max(0.0, a_raw)

    k_val = (v_hat / a_hat) if a_hat > 1e-12 else float("inf")

    results: list[GroupCredibilityResult] = []
    for g, tot_m, xb in zip(groups, m_i, x_bar_i):
        z = 0.0 if math.isinf(k_val) else (tot_m / (tot_m + k_val))
        cred_prem = z * xb + (1.0 - z) * mu_hat
        results.append(
            GroupCredibilityResult(
                group_id=g.group_id,
                total_exposure=round(tot_m, 2),
                raw_pure_premium=round(xb, 2),
                credibility_z=round(z, 4),
                credibility_premium=round(cred_prem, 2),
                shrinkage_delta=round(cred_prem - xb, 2),
            )
        )

    return BuhlmannStraubReport(
        collective_mean_mu=round(mu_hat, 2),
        epv_v_hat=round(v_hat, 2),
        vhm_a_hat=round(a_hat, 2),
        buhlmann_k=round(k_val, 2) if not math.isinf(k_val) else float("inf"),
        results=results,
    )


def sample_commercial_fleet_book() -> list[RiskGroup]:
    """Sample 5-fleet commercial auto experience dataset spanning 4 policy years."""
    return [
        RiskGroup("Fleet_Alpha_Urban", [120, 135, 140, 150], [162_000, 198_000, 189_000, 217_500]),
        RiskGroup("Fleet_Beta_Regional", [45, 50, 52, 55], [40_500, 49_000, 45_240, 52_800]),
        RiskGroup("Fleet_Gamma_Startup", [12, 15, 18, 20], [21_600, 15_000, 32_400, 26_000]),
        RiskGroup("Fleet_Delta_Highway", [240, 260, 255, 280], [211_200, 239_200, 224_400, 257_600]),
        RiskGroup("Fleet_Epsilon_Courier", [30, 28, 35, 32], [51_000, 42_000, 61_250, 49_600]),
    ]
