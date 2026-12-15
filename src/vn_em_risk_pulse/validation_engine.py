"""Anti-overfit statistical validation (PSR, DSR, MinTRL) & transaction-cost sensitivity matrix."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
from scipy import stats

from vn_em_risk_pulse.models import (
    CostSensitivityPoint,
    ValidationMetrics,
    finite_float,
)

TRADING_DAYS_PER_YEAR = 252.0
EULER_MASCHERONI = 0.5772156649015329
_Z_CONF_95 = 1.6448536269514722
TC_SENSITIVITY_GRID_BPS: tuple[float, ...] = (0.0, 20.0, 40.0, 60.0, 100.0)


def _evaluate_tc_point(
    compounded_ann_return: float,
    mean_excess_ann: float,
    ann_vol: float,
    tc_bps_round_trip: float,
    annualized_turnover: float,
) -> CostSensitivityPoint:
    annual_cost_drag = finite_float((tc_bps_round_trip / 10_000.0) * annualized_turnover, 0.0)
    net_ann_ret = finite_float(compounded_ann_return - annual_cost_drag, -1.0)
    net_sharpe = (
        finite_float((mean_excess_ann - annual_cost_drag) / ann_vol, 0.0)
        if ann_vol > 1e-12
        else 0.0
    )
    return CostSensitivityPoint(
        tc_bps_round_trip=float(tc_bps_round_trip),
        annual_cost_drag=annual_cost_drag,
        net_annual_return=net_ann_ret,
        net_sharpe=net_sharpe,
    )


def _gate_verdict(dsr: float, net_sharpe: float, sr_hat: float) -> str:
    if sr_hat <= 0.0 or net_sharpe <= 0.0:
        return "FAIL"
    if dsr >= 0.95 and net_sharpe >= 0.50:
        return "PASS"
    if dsr >= 0.70 and net_sharpe >= 0.30:
        return "WARN"
    return "FAIL"


def compute_validation_metrics(
    portfolio_returns: pd.Series,
    num_trials: int,
    base_tc_bps: float,
    annualized_turnover: float = 2.0,
    risk_free_annual: float = 0.045,
) -> ValidationMetrics:
    """Compute Bailey & Lopez de Prado PSR/DSR/MinTRL (in daily units) and net TC matrix."""
    clean = portfolio_returns.dropna()
    n = len(clean)
    if n < 2:
        raise ValueError("Need at least 2 observations for statistical validation.")

    r_np = clean.to_numpy(dtype=float)
    compounded = float(np.prod(1.0 + r_np))
    compounded_ann = (
        finite_float((compounded ** (TRADING_DAYS_PER_YEAR / n)) - 1.0, -1.0)
        if compounded > 0.0
        else -1.0
    )

    std_d = float(np.std(r_np, ddof=1))
    ann_vol = finite_float(std_d * math.sqrt(TRADING_DAYS_PER_YEAR), 0.0)
    rf_daily = risk_free_annual / TRADING_DAYS_PER_YEAR
    mean_excess_d = float(np.mean(r_np - rf_daily))
    mean_excess_ann = mean_excess_d * TRADING_DAYS_PER_YEAR

    tc_grid = [
        _evaluate_tc_point(compounded_ann, mean_excess_ann, ann_vol, tc, annualized_turnover)
        for tc in TC_SENSITIVITY_GRID_BPS
    ]
    base_pt = _evaluate_tc_point(
        compounded_ann, mean_excess_ann, ann_vol, base_tc_bps, annualized_turnover
    )

    if std_d <= 1e-12:
        return ValidationMetrics(
            num_trials=num_trials,
            observed_daily_sharpe=0.0,
            expected_max_daily_sharpe=0.0,
            psr=0.5,
            dsr=0.0,
            min_trl_years=None,
            base_tc_bps=base_tc_bps,
            net_annual_return_at_base_tc=base_pt.net_annual_return,
            net_sharpe_at_base_tc=0.0,
            tc_sensitivity=tc_grid,
            gate_verdict="FAIL",
        )

    sr_hat = mean_excess_d / std_d
    skew_val = finite_float(float(stats.skew(r_np, bias=False)), 0.0)
    kurt_pearson = finite_float(float(stats.kurtosis(r_np, fisher=False, bias=False)), 3.0)

    denom_var = max(1e-6, 1.0 - skew_val * sr_hat + ((kurt_pearson - 1.0) / 4.0) * (sr_hat ** 2))
    var_sr = denom_var / max(1, n - 1)
    se_sr = math.sqrt(var_sr)

    psr = finite_float(float(stats.norm.cdf(sr_hat / se_sr)), 0.5)

    if num_trials <= 1:
        sr0 = 0.0
        dsr = psr
    else:
        z1 = float(stats.norm.ppf(1.0 - 1.0 / num_trials))
        z2 = float(stats.norm.ppf(1.0 - 1.0 / (num_trials * math.e)))
        sr0 = se_sr * ((1.0 - EULER_MASCHERONI) * z1 + EULER_MASCHERONI * z2)
        dsr = finite_float(float(stats.norm.cdf((sr_hat - sr0) / se_sr)), 0.0)

    if sr_hat <= 0.0:
        min_trl_years: float | None = None
    else:
        min_trl_days = 1.0 + denom_var * ((_Z_CONF_95 / sr_hat) ** 2)
        min_trl_years = finite_float(min_trl_days / TRADING_DAYS_PER_YEAR, 0.0)

    verdict = _gate_verdict(dsr, base_pt.net_sharpe, sr_hat)

    return ValidationMetrics(
        num_trials=num_trials,
        observed_daily_sharpe=finite_float(sr_hat, 0.0),
        expected_max_daily_sharpe=finite_float(sr0, 0.0),
        psr=psr,
        dsr=dsr,
        min_trl_years=min_trl_years,
        base_tc_bps=base_tc_bps,
        net_annual_return_at_base_tc=base_pt.net_annual_return,
        net_sharpe_at_base_tc=base_pt.net_sharpe,
        tc_sensitivity=tc_grid,
        gate_verdict=verdict,  # type: ignore[arg-type]
    )
