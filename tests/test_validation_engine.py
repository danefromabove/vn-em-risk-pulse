"""Tests for daily-frequency PSR, DSR, MinTRL anti-overfit gate, and TC sensitivity matrix."""

import numpy as np
import pandas as pd
import pytest

from vn_em_risk_pulse.validation_engine import compute_validation_metrics


def _synthetic_returns(n_days: int = 755, daily_mean: float = 0.0012, daily_std: float = 0.012, seed: int = 7) -> pd.Series:
    rng = np.random.default_rng(seed)
    rets = rng.normal(daily_mean, daily_std, size=n_days)
    # Match target sample mean/std accurately for deterministic assertions
    rets = (rets - rets.mean()) / rets.std(ddof=1) * daily_std + daily_mean
    dates = pd.bdate_range(end="2026-12-15", periods=n_days)
    return pd.Series(rets, index=dates, name="portfolio_return")


def test_dsr_equals_psr_when_single_trial_and_strictly_decreases_with_trials() -> None:
    rets = _synthetic_returns(n_days=755, daily_mean=0.0012, daily_std=0.012)

    v1 = compute_validation_metrics(rets, num_trials=1, base_tc_bps=40.0)
    v50 = compute_validation_metrics(rets, num_trials=50, base_tc_bps=40.0)
    v500 = compute_validation_metrics(rets, num_trials=500, base_tc_bps=40.0)

    assert v1.dsr == pytest.approx(v1.psr, rel=1e-9)
    assert v1.expected_max_daily_sharpe == 0.0
    assert v1.dsr > v50.dsr > v500.dsr
    assert v50.expected_max_daily_sharpe < v500.expected_max_daily_sharpe
    assert v1.psr == v50.psr == v500.psr


def test_tc_sensitivity_monotonically_degrades_net_return_and_sharpe() -> None:
    rets = _synthetic_returns(n_days=504, daily_mean=0.001, daily_std=0.014)
    val = compute_validation_metrics(rets, num_trials=10, base_tc_bps=40.0, annualized_turnover=3.0)

    assert [pt.tc_bps_round_trip for pt in val.tc_sensitivity] == [0.0, 20.0, 40.0, 60.0, 100.0]
    net_rets = [pt.net_annual_return for pt in val.tc_sensitivity]
    net_sharpes = [pt.net_sharpe for pt in val.tc_sensitivity]
    assert all(net_rets[i] > net_rets[i + 1] for i in range(len(net_rets) - 1))
    assert all(net_sharpes[i] > net_sharpes[i + 1] for i in range(len(net_sharpes) - 1))


def test_min_trl_is_none_for_negative_sharpe_and_gate_verdict_transitions() -> None:
    strong_rets = _synthetic_returns(n_days=1008, daily_mean=0.0018, daily_std=0.011)
    weak_rets = _synthetic_returns(n_days=504, daily_mean=-0.0005, daily_std=0.015)

    pass_val = compute_validation_metrics(strong_rets, num_trials=1, base_tc_bps=20.0, annualized_turnover=1.0)
    fail_overfit = compute_validation_metrics(strong_rets, num_trials=5000, base_tc_bps=20.0, annualized_turnover=1.0)
    neg_val = compute_validation_metrics(weak_rets, num_trials=1, base_tc_bps=40.0)

    assert pass_val.gate_verdict == "PASS"
    assert pass_val.min_trl_years is not None and pass_val.min_trl_years > 0.0
    assert fail_overfit.gate_verdict in {"WARN", "FAIL"}
    assert neg_val.min_trl_years is None
    assert neg_val.gate_verdict == "FAIL"


def test_zero_vol_returns_fail_validation_cleanly_without_nan() -> None:
    dates = pd.bdate_range(end="2026-12-15", periods=60)
    flat = pd.Series(np.zeros(60), index=dates)
    val = compute_validation_metrics(flat, num_trials=5, base_tc_bps=40.0)
    assert val.observed_daily_sharpe == 0.0
    assert val.min_trl_years is None
    assert val.gate_verdict == "FAIL"
