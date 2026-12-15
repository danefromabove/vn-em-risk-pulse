"""Tests for Pydantic input/output domain schemas and finite-JSON invariants."""

import json
import pytest
from pydantic import ValidationError

from vn_em_risk_pulse.models import (
    AuditReport,
    CostSensitivityPoint,
    Holding,
    LiquidityMetrics,
    PortfolioInput,
    PositionLiquidity,
    RiskMetrics,
    StressScenarioResult,
    TimeSeriesPoint,
    ValidationMetrics,
)


def _sample_holdings() -> list[Holding]:
    return [
        Holding(ticker=" fpt ", weight=0.40),
        Holding(ticker="vcb", weight=0.35),
        Holding(ticker="HPG", weight=0.25),
    ]


def test_holding_normalizes_ticker_and_rejects_invalid() -> None:
    h = Holding(ticker=" fpt ", weight=0.25)
    assert h.ticker == "FPT"
    assert h.weight == 0.25

    with pytest.raises(ValidationError):
        Holding(ticker="   ", weight=0.25)

    with pytest.raises(ValidationError):
        Holding(ticker="FPT", weight=0.0)

    with pytest.raises(ValidationError):
        Holding(ticker="FPT", weight=-0.1)


def test_portfolio_input_validates_weights_and_duplicates() -> None:
    p = PortfolioInput(holdings=_sample_holdings())
    assert [h.ticker for h in p.holdings] == ["FPT", "VCB", "HPG"]
    assert p.aum_vnd == 10_000_000_000.0

    # Minor rounding tolerance (within 1e-3) is allowed
    p_tol = PortfolioInput(
        holdings=[
            Holding(ticker="FPT", weight=0.3333),
            Holding(ticker="VCB", weight=0.3333),
            Holding(ticker="HPG", weight=0.3333),
        ]
    )
    assert len(p_tol.holdings) == 3

    # Empty holdings rejected
    with pytest.raises(ValidationError):
        PortfolioInput(holdings=[])

    # Duplicate normalized tickers rejected
    with pytest.raises(ValidationError):
        PortfolioInput(
            holdings=[
                Holding(ticker="fpt", weight=0.5),
                Holding(ticker=" FPT ", weight=0.5),
            ]
        )

    # Weights not summing to 1.0 rejected
    with pytest.raises(ValidationError):
        PortfolioInput(
            holdings=[
                Holding(ticker="FPT", weight=0.5),
                Holding(ticker="VCB", weight=0.4),
            ]
        )

    # Invalid scalar parameters rejected
    with pytest.raises(ValidationError):
        PortfolioInput(aum_vnd=0.0, holdings=_sample_holdings())

    with pytest.raises(ValidationError):
        PortfolioInput(num_trials=0, holdings=_sample_holdings())

    with pytest.raises(ValidationError):
        PortfolioInput(adv_participation_cap=1.5, holdings=_sample_holdings())

    with pytest.raises(ValidationError):
        PortfolioInput(tc_bps_round_trip=-5.0, holdings=_sample_holdings())


def test_output_models_reject_nan_and_inf() -> None:
    valid_risk = RiskMetrics(
        annualized_return=0.14,
        annualized_vol=0.21,
        sharpe_ratio=0.45,
        sortino_ratio=0.62,
        max_drawdown=-0.18,
        max_drawdown_duration_days=42,
        var_95_hist=0.022,
        cvar_95_hist=0.031,
        var_99_hist=0.038,
        cvar_99_hist=0.049,
        var_95_cf=0.024,
        skewness=-0.35,
        excess_kurtosis=1.8,
        beta=0.92,
        tracking_error=0.08,
        information_ratio=0.40,
        hhi_concentration=0.345,
        effective_n=2.90,
        sector_weights={"Technology": 0.40, "Banking": 0.35, "Materials": 0.25},
    )
    assert valid_risk.sharpe_ratio == 0.45

    with pytest.raises(ValidationError):
        RiskMetrics(**{**valid_risk.model_dump(), "sharpe_ratio": float("nan")})

    with pytest.raises(ValidationError):
        RiskMetrics(**{**valid_risk.model_dump(), "annualized_vol": float("inf")})

    with pytest.raises(ValidationError):
        RiskMetrics(
            **{
                **valid_risk.model_dump(),
                "sector_weights": {"Technology": float("nan")},
            }
        )


def test_audit_report_serializes_with_strict_json() -> None:
    portfolio = PortfolioInput(holdings=_sample_holdings())
    risk = RiskMetrics(
        annualized_return=0.12,
        annualized_vol=0.18,
        sharpe_ratio=0.42,
        sortino_ratio=0.55,
        max_drawdown=-0.15,
        max_drawdown_duration_days=30,
        var_95_hist=0.02,
        cvar_95_hist=0.028,
        var_99_hist=0.034,
        cvar_99_hist=0.045,
        var_95_cf=0.021,
        skewness=-0.2,
        excess_kurtosis=1.1,
        beta=0.88,
        tracking_error=0.07,
        information_ratio=0.35,
        hhi_concentration=0.345,
        effective_n=2.9,
        sector_weights={"Technology": 0.40, "Banking": 0.35, "Materials": 0.25},
    )
    pos = PositionLiquidity(
        ticker="FPT",
        sector="Technology",
        weight=0.40,
        position_value_vnd=4_000_000_000.0,
        adv_vnd=450_000_000_000.0,
        max_daily_exit_vnd=45_000_000_000.0,
        days_to_liquidate_normal=0.09,
        days_to_liquidate_hose_stress=0.22,
        market_impact_bps=4.2,
        free_float_pct=78.0,
        foreign_room_left_pct=0.5,
        ftse_em_ready=True,
        illiquid=False,
    )
    liq = LiquidityMetrics(
        positions=[pos],
        weighted_dtl_normal=0.09,
        weighted_dtl_stress=0.22,
        max_position_dtl_normal=0.09,
        max_position_dtl_stress=0.22,
        pct_liquidated_in_1d=100.0,
        pct_liquidated_in_5d=100.0,
        ftse_investable_weight_pct=100.0,
        estimated_annual_cost_drag_bps=98.0,
        liquidity_grade="A",
    )
    val = ValidationMetrics(
        num_trials=20,
        observed_daily_sharpe=0.04,
        expected_max_daily_sharpe=0.03,
        psr=0.86,
        dsr=0.72,
        min_trl_years=2.1,
        base_tc_bps=40.0,
        net_annual_return_at_base_tc=0.112,
        net_sharpe_at_base_tc=0.37,
        tc_sensitivity=[
            CostSensitivityPoint(
                tc_bps_round_trip=40.0,
                annual_cost_drag=0.008,
                net_annual_return=0.112,
                net_sharpe=0.37,
            )
        ],
        gate_verdict="FAIL",
    )
    stress = StressScenarioResult(
        scenario_id="hose_tail",
        name="Systemic Tail Crash",
        description="Three limit-down sessions",
        portfolio_impact_pct=-0.21,
        estimated_loss_vnd=2_100_000_000.0,
        stressed_aum_vnd=7_900_000_000.0,
        worst_holding_ticker="FPT",
        worst_holding_impact_pct=-0.21,
        estimated_exit_days_under_stress=0.22,
    )
    ts = [
        TimeSeriesPoint(
            date="2026-09-21",
            portfolio_cum_return=0.0,
            benchmark_cum_return=0.0,
            portfolio_drawdown=0.0,
        )
    ]
    report = AuditReport(
        generated_at="2026-12-15T00:00:00Z",
        data_source="offline",
        period_start="2023-12-15",
        period_end="2026-12-15",
        observations=756,
        portfolio=portfolio,
        risk=risk,
        liquidity=liq,
        validation=val,
        stress_tests=[stress],
        time_series=ts,
        actionable_recommendations=["Reduce trial count or increase sample horizon."],
        warnings=[],
    )
    serialized = json.dumps(report.model_dump(mode="json"), allow_nan=False)
    assert "FPT" in serialized
