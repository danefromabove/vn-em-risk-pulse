"""HOSE microstructure liquidity, +-7% stress DTL, market impact & FTSE EM readiness engine."""

from __future__ import annotations

import math

from vn_em_risk_pulse.data_provider import StockMetadata
from vn_em_risk_pulse.models import (
    LiquidityMetrics,
    PortfolioInput,
    PositionLiquidity,
    finite_float,
)

# HOSE limit-down freezes exit depth by ~60%, multiplying liquidation horizon by 2.5x
HOSE_STRESS_DTL_MULTIPLIER = 2.5
ILLIQUID_DTL_SENTINEL = 999.0
ILLIQUID_IMPACT_BPS = 1000.0
FTSE_MIN_ADV_VND = 20_000_000_000.0
FTSE_MIN_FREE_FLOAT_PCT = 15.0
IMPACT_COEFF_Y = 0.50


def _assign_liquidity_grade(
    has_illiquid: bool, max_stress_dtl: float, pct_5d: float
) -> str:
    if has_illiquid or max_stress_dtl > 15.0 or pct_5d < 60.0:
        return "D"
    if max_stress_dtl <= 2.0 and pct_5d >= 95.0:
        return "A"
    if max_stress_dtl <= 5.0 and pct_5d >= 80.0:
        return "B"
    return "C"


def compute_liquidity_metrics(
    portfolio: PortfolioInput,
    metadata: dict[str, StockMetadata],
    asset_vols: dict[str, float] | None = None,
) -> LiquidityMetrics:
    """Assess HOSE normal/stress exit horizon, square-root impact, and FTSE EM eligibility."""
    vols = asset_vols or {}
    positions: list[PositionLiquidity] = []
    has_illiquid = False

    for holding in portfolio.holdings:
        meta = metadata[holding.ticker]
        pos_val = portfolio.aum_vnd * holding.weight
        adv = max(0.0, float(meta.adv_vnd))
        max_exit = adv * portfolio.adv_participation_cap
        ann_vol = vols.get(holding.ticker, 0.25)
        daily_sigma = max(0.005, ann_vol / math.sqrt(252.0))

        if adv <= 0.0 or max_exit <= 0.0:
            has_illiquid = True
            illiquid = True
            dtl_normal = ILLIQUID_DTL_SENTINEL
            dtl_stress = ILLIQUID_DTL_SENTINEL
            impact_bps = ILLIQUID_IMPACT_BPS
            ftse_ready = False
        else:
            illiquid = False
            dtl_normal = finite_float(pos_val / max_exit, ILLIQUID_DTL_SENTINEL)
            dtl_stress = finite_float(dtl_normal * HOSE_STRESS_DTL_MULTIPLIER, ILLIQUID_DTL_SENTINEL)
            impact_bps = finite_float(
                IMPACT_COEFF_Y * daily_sigma * math.sqrt(pos_val / adv) * 10_000.0,
                0.0,
            )
            ftse_ready = (
                meta.ftse_em_candidate
                and adv >= FTSE_MIN_ADV_VND
                and meta.free_float_pct >= FTSE_MIN_FREE_FLOAT_PCT
                and meta.foreign_room_left_pct > 0.0
            )

        positions.append(
            PositionLiquidity(
                ticker=holding.ticker,
                sector=meta.sector,
                weight=holding.weight,
                position_value_vnd=pos_val,
                adv_vnd=adv,
                max_daily_exit_vnd=max_exit,
                days_to_liquidate_normal=dtl_normal,
                days_to_liquidate_hose_stress=dtl_stress,
                market_impact_bps=impact_bps,
                free_float_pct=meta.free_float_pct,
                foreign_room_left_pct=meta.foreign_room_left_pct,
                ftse_em_ready=ftse_ready,
                illiquid=illiquid,
            )
        )

    weighted_dtl_normal = finite_float(
        sum(p.weight * p.days_to_liquidate_normal for p in positions), 0.0
    )
    weighted_dtl_stress = finite_float(
        sum(p.weight * p.days_to_liquidate_hose_stress for p in positions), 0.0
    )
    max_dtl_normal = max(p.days_to_liquidate_normal for p in positions)
    max_dtl_stress = max(p.days_to_liquidate_hose_stress for p in positions)

    pct_1d = 0.0
    pct_5d = 0.0
    for p in positions:
        if p.illiquid or p.position_value_vnd <= 0.0:
            continue
        pct_1d += p.weight * min(1.0, p.max_daily_exit_vnd / p.position_value_vnd) * 100.0
        pct_5d += p.weight * min(1.0, (5.0 * p.max_daily_exit_vnd) / p.position_value_vnd) * 100.0

    ftse_weight_pct = sum(p.weight * 100.0 for p in positions if p.ftse_em_ready)
    rt_impact_bps = 2.0 * sum(p.weight * p.market_impact_bps for p in positions)
    est_annual_drag_bps = finite_float(
        (portfolio.tc_bps_round_trip + rt_impact_bps) * portfolio.annualized_turnover,
        0.0,
    )
    grade = _assign_liquidity_grade(has_illiquid, max_dtl_stress, pct_5d)

    return LiquidityMetrics(
        positions=positions,
        weighted_dtl_normal=weighted_dtl_normal,
        weighted_dtl_stress=weighted_dtl_stress,
        max_position_dtl_normal=max_dtl_normal,
        max_position_dtl_stress=max_dtl_stress,
        pct_liquidated_in_1d=finite_float(pct_1d, 0.0),
        pct_liquidated_in_5d=finite_float(pct_5d, 0.0),
        ftse_investable_weight_pct=finite_float(ftse_weight_pct, 0.0),
        estimated_annual_cost_drag_bps=est_annual_drag_bps,
        liquidity_grade=grade,  # type: ignore[arg-type]
    )
