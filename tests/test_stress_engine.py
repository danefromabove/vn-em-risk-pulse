"""Tests for Vietnam macro & HOSE microstructure stress scenarios."""

import pytest

from vn_em_risk_pulse.data_provider import OfflineVNDataProvider, VN30_UNIVERSE, sample_vn30_portfolio
from vn_em_risk_pulse.liquidity_engine import compute_liquidity_metrics
from vn_em_risk_pulse.models import Holding, PortfolioInput
from vn_em_risk_pulse.risk_engine import compute_portfolio_returns, compute_risk_metrics
from vn_em_risk_pulse.stress_engine import run_vn_stress_tests


def test_four_vn_stress_scenarios_and_systemic_crash_math() -> None:
    portfolio = sample_vn30_portfolio()
    weights = portfolio.weight_map()
    dataset = OfflineVNDataProvider().load(list(weights), n_days=252)
    port_rets = compute_portfolio_returns(dataset.prices, weights)
    bench_rets = dataset.benchmark_prices.pct_change().dropna()
    risk, _ = compute_risk_metrics(port_rets, bench_rets, weights, dataset.metadata)
    liq = compute_liquidity_metrics(portfolio, dataset.metadata)

    results = run_vn_stress_tests(portfolio, dataset.metadata, risk, liq)
    assert len(results) == 4
    ids = {r.scenario_id for r in results}
    assert ids == {
        "2022_bond_margin_crunch",
        "foreign_em_outflow",
        "vnd_rate_hike_shock",
        "hose_limit_down_crash",
    }

    systemic = next(r for r in results if r.scenario_id == "hose_limit_down_crash")
    assert pytest.approx(-0.21, abs=1e-6) == systemic.portfolio_impact_pct
    assert pytest.approx(portfolio.aum_vnd * 0.21, rel=1e-6) == systemic.estimated_loss_vnd
    assert pytest.approx(portfolio.aum_vnd * 0.79, rel=1e-6) == systemic.stressed_aum_vnd


def test_sector_concentration_drives_higher_2022_bond_crunch_loss() -> None:
    real_estate_heavy = PortfolioInput(
        name="Real Estate Heavy",
        aum_vnd=10_000_000_000.0,
        holdings=[Holding(ticker="VHM", weight=0.60), Holding(ticker="SSI", weight=0.40)],
    )
    defensive = PortfolioInput(
        name="Defensive Staples & Tech",
        aum_vnd=10_000_000_000.0,
        holdings=[Holding(ticker="VNM", weight=0.50), Holding(ticker="FPT", weight=0.50)],
    )

    dummy_risk = {
        ticker: VN30_UNIVERSE[ticker] for ticker in ["VHM", "SSI", "VNM", "FPT"]
    }
    ds1 = OfflineVNDataProvider().load(["VHM", "SSI"], n_days=100)
    r1, _ = compute_risk_metrics(
        compute_portfolio_returns(ds1.prices, real_estate_heavy.weight_map()),
        ds1.benchmark_prices.pct_change().dropna(),
        real_estate_heavy.weight_map(),
        ds1.metadata,
    )
    ds2 = OfflineVNDataProvider().load(["VNM", "FPT"], n_days=100)
    r2, _ = compute_risk_metrics(
        compute_portfolio_returns(ds2.prices, defensive.weight_map()),
        ds2.benchmark_prices.pct_change().dropna(),
        defensive.weight_map(),
        ds2.metadata,
    )

    s1 = run_vn_stress_tests(real_estate_heavy, dummy_risk, r1)
    s2 = run_vn_stress_tests(defensive, dummy_risk, r2)

    crunch_heavy = next(s for s in s1 if s.scenario_id == "2022_bond_margin_crunch")
    crunch_def = next(s for s in s2 if s.scenario_id == "2022_bond_margin_crunch")
    assert crunch_heavy.portfolio_impact_pct < crunch_def.portfolio_impact_pct
    assert crunch_heavy.worst_holding_ticker == "VHM"
