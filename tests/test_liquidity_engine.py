"""Tests for HOSE microstructure liquidity, stress exit horizon, and FTSE readiness engine."""

import pytest

from vn_em_risk_pulse.data_provider import StockMetadata, VN30_UNIVERSE, sample_vn30_portfolio
from vn_em_risk_pulse.liquidity_engine import compute_liquidity_metrics
from vn_em_risk_pulse.models import Holding, PortfolioInput


def test_liquidity_metrics_monotonic_with_aum_and_hose_stress() -> None:
    small_p = sample_vn30_portfolio()
    large_p = small_p.model_copy(update={"aum_vnd": 500_000_000_000.0})

    small_liq = compute_liquidity_metrics(small_p, VN30_UNIVERSE)
    large_liq = compute_liquidity_metrics(large_p, VN30_UNIVERSE)

    assert large_liq.weighted_dtl_normal > small_liq.weighted_dtl_normal
    assert small_liq.weighted_dtl_stress == pytest.approx(small_liq.weighted_dtl_normal * 2.5, rel=1e-4)
    assert 0.0 <= large_liq.pct_liquidated_in_1d <= large_liq.pct_liquidated_in_5d <= 100.0
    assert small_liq.pct_liquidated_in_1d >= large_liq.pct_liquidated_in_1d


def test_zero_adv_holding_marks_illiquid_without_zerodivision() -> None:
    p = PortfolioInput(
        name="Illiquid Test",
        aum_vnd=50_000_000_000.0,
        holdings=[
            Holding(ticker="FPT", weight=0.70),
            Holding(ticker="ZERO", weight=0.30),
        ],
    )
    meta = {
        "FPT": VN30_UNIVERSE["FPT"],
        "ZERO": StockMetadata(
            ticker="ZERO",
            name="Frozen SmallCap",
            sector="Industrial",
            adv_vnd=0.0,
            free_float_pct=10.0,
            foreign_room_left_pct=0.0,
            ftse_em_candidate=False,
        ),
    }

    liq = compute_liquidity_metrics(p, meta)
    zero_pos = next(pos for pos in liq.positions if pos.ticker == "ZERO")
    assert zero_pos.illiquid is True
    assert zero_pos.days_to_liquidate_normal == 999.0
    assert zero_pos.days_to_liquidate_hose_stress == 999.0
    assert zero_pos.ftse_em_ready is False
    assert liq.liquidity_grade == "D"


def test_ftse_em_readiness_penalizes_full_fol_and_low_float() -> None:
    p = PortfolioInput(
        name="Blocked FOL & Low Float",
        aum_vnd=10_000_000_000.0,
        holdings=[
            Holding(ticker="TCB", weight=0.50),  # FOL room = 0.0%
            Holding(ticker="GAS", weight=0.50),  # Free float = 4.2% < 15%
        ],
    )
    liq = compute_liquidity_metrics(p, {"TCB": VN30_UNIVERSE["TCB"], "GAS": VN30_UNIVERSE["GAS"]})
    assert liq.ftse_investable_weight_pct == 0.0
