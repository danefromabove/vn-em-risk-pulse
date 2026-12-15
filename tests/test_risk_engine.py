"""Tests for portfolio tail-risk, drawdown, tracking, and concentration engine."""

import numpy as np
import pandas as pd
import pytest

from vn_em_risk_pulse.data_provider import OfflineVNDataProvider, VN30_UNIVERSE, sample_vn30_portfolio
from vn_em_risk_pulse.risk_engine import compute_portfolio_returns, compute_risk_metrics


def test_risk_metrics_ordering_and_concentration_on_sample_portfolio() -> None:
    portfolio = sample_vn30_portfolio()
    weights = portfolio.weight_map()
    dataset = OfflineVNDataProvider().load(list(weights), n_days=756, seed=20260921)

    port_rets = compute_portfolio_returns(dataset.prices, weights)
    bench_rets = dataset.benchmark_prices.pct_change().dropna()
    risk, ts = compute_risk_metrics(port_rets, bench_rets, weights, dataset.metadata)

    assert risk.annualized_vol > 0.0
    assert risk.max_drawdown <= 0.0
    assert risk.max_drawdown_duration_days >= 0
    assert 0.0 <= risk.var_95_hist <= risk.cvar_95_hist
    assert risk.var_95_hist <= risk.var_99_hist <= risk.cvar_99_hist
    assert risk.var_95_cf >= 0.0

    # HHI and effective N sanity for 8-stock core portfolio
    expected_hhi = sum(w ** 2 for w in weights.values())
    assert pytest.approx(expected_hhi, abs=1e-6) == risk.hhi_concentration
    assert pytest.approx(1.0 / expected_hhi, abs=1e-4) == risk.effective_n
    assert pytest.approx(1.0, abs=1e-4) == sum(risk.sector_weights.values())
    assert len(ts) == len(port_rets) + 1


def test_zero_volatility_series_produces_finite_zero_ratios() -> None:
    dates = pd.bdate_range(end="2026-12-15", periods=60)
    flat_prices = pd.DataFrame({"FPT": np.full(60, 100_000.0)}, index=dates)
    flat_bench = pd.Series(np.full(60, 1_250.0), index=dates, name="VNINDEX")

    weights = {"FPT": 1.0}
    port_rets = compute_portfolio_returns(flat_prices, weights)
    bench_rets = flat_bench.pct_change().dropna()

    risk, _ = compute_risk_metrics(port_rets, bench_rets, weights, {"FPT": VN30_UNIVERSE["FPT"]})

    assert risk.annualized_vol == 0.0
    assert risk.sharpe_ratio == 0.0
    assert risk.sortino_ratio == 0.0
    assert risk.beta == 0.0
    assert risk.tracking_error == 0.0
    assert risk.information_ratio == 0.0
    assert risk.var_95_cf == 0.0
    assert risk.max_drawdown == 0.0


def test_cornish_fisher_var_resists_extreme_skew_tail_inversion() -> None:
    dates = pd.bdate_range(end="2026-12-15", periods=253)
    rng = np.random.default_rng(42)
    rets = rng.normal(0.0005, 0.012, size=252)
    # Inject extreme downside tail outliers creating harsh negative skew & high kurtosis
    rets[10] = -0.07
    rets[50] = -0.07
    rets[120] = -0.07
    rets[200] = -0.07

    port_rets = pd.Series(rets, index=dates[1:])
    bench_rets = pd.Series(rng.normal(0.0002, 0.01, size=252), index=dates[1:])

    risk, _ = compute_risk_metrics(
        port_rets,
        bench_rets,
        {"FPT": 1.0},
        {"FPT": VN30_UNIVERSE["FPT"]},
    )
    assert risk.skewness < -1.0
    assert risk.excess_kurtosis > 3.0
    assert np.isfinite(risk.var_95_cf)
    assert risk.var_95_cf > 0.0
