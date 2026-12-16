"""Pydantic v2 domain models and strict finite-JSON guards for VN EM Risk Pulse."""

from __future__ import annotations

import math
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator, model_validator


def finite_float(value: float, fallback: float = 0.0) -> float:
    """Return a finite Python float, substituting fallback if NaN/Inf occurs."""
    val = float(value)
    return val if math.isfinite(val) else fallback


def _assert_all_finite(obj: Any, path: str = "") -> None:
    """Recursively verify that no float inside containers is NaN or infinite."""
    if isinstance(obj, float):
        if not math.isfinite(obj):
            raise ValueError(f"Non-finite float encountered at '{path or 'value'}': {obj!r}")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            _assert_all_finite(v, f"{path}.{k}" if path else str(k))
    elif isinstance(obj, (list, tuple)):
        for idx, item in enumerate(obj):
            _assert_all_finite(item, f"{path}[{idx}]")
    elif isinstance(obj, BaseModel):
        # Nested BaseModels validate themselves; inspect raw fields for safety.
        for field_name in type(obj).model_fields:
            _assert_all_finite(getattr(obj, field_name), f"{path}.{field_name}" if path else field_name)


class _FiniteModel(BaseModel):
    """Base schema ensuring all numeric fields serialize cleanly without NaN or Inf."""

    @model_validator(mode="after")
    def _validate_finite_numbers(self) -> _FiniteModel:
        for field_name in type(self).model_fields:
            _assert_all_finite(getattr(self, field_name), field_name)
        return self


class Holding(BaseModel):
    """Single portfolio equity holding."""

    ticker: str = Field(..., description="HOSE/HNX stock ticker symbol (normalized uppercase).")
    weight: float = Field(..., gt=0.0, le=1.0, description="Portfolio allocation weight in (0, 1].")

    @field_validator("ticker")
    @classmethod
    def _normalize_ticker(cls, v: str) -> str:
        cleaned = v.strip().upper()
        if not cleaned:
            raise ValueError("Ticker symbol cannot be empty.")
        return cleaned

    @field_validator("weight")
    @classmethod
    def _check_finite_weight(cls, v: float) -> float:
        if not math.isfinite(v):
            raise ValueError("Holding weight must be a finite float.")
        return float(v)


class PortfolioInput(BaseModel):
    """Validated input specification for a Vietnam equity portfolio audit."""

    name: str = Field(default="VN30 Core Portfolio", min_length=1, max_length=120)
    aum_vnd: float = Field(default=10_000_000_000.0, gt=0.0, description="Portfolio AUM in VND.")
    holdings: list[Holding] = Field(..., min_length=1, description="Non-empty list of holdings.")
    benchmark: str = Field(default="VNINDEX", min_length=1, max_length=32)
    num_trials: int = Field(default=20, ge=1, le=100_000, description="Backtest trials tested.")
    tc_bps_round_trip: float = Field(default=40.0, ge=0.0, le=1_000.0, description="Round-trip TC in bps.")
    adv_participation_cap: float = Field(default=0.10, gt=0.0, le=1.0, description="Max daily ADV share.")
    annualized_turnover: float = Field(default=2.0, ge=0.0, le=100.0, description="Annual round-trip turnover.")
    data_source: Literal["offline", "vnstock", "csv"] = Field(default="offline")
    prices_dir: str | None = Field(
        default=None,
        description="Directory containing <TICKER>.csv and VNINDEX.csv when data_source='csv'.",
    )
    metadata_file: str | None = Field(
        default=None,
        description="Optional path to custom StockMetadata CSV overriding ADV/free-float/FOL.",
    )

    @field_validator("name", "benchmark")
    @classmethod
    def _strip_text(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("String field cannot be empty.")
        return cleaned

    @model_validator(mode="after")
    def _validate_portfolio_constraints(self) -> PortfolioInput:
        _assert_all_finite(self.aum_vnd, "aum_vnd")
        _assert_all_finite(self.tc_bps_round_trip, "tc_bps_round_trip")
        _assert_all_finite(self.adv_participation_cap, "adv_participation_cap")
        _assert_all_finite(self.annualized_turnover, "annualized_turnover")

        seen: set[str] = set()
        total_weight = 0.0
        for h in self.holdings:
            if h.ticker in seen:
                raise ValueError(f"Duplicate ticker in holdings: {h.ticker}")
            seen.add(h.ticker)
            total_weight += h.weight

        if abs(total_weight - 1.0) > 1e-3:
            raise ValueError(f"Holding weights must sum to 1.0 (got {total_weight:.6f}).")
        return self

    def weight_map(self) -> dict[str, float]:
        """Return normalized ticker -> weight dictionary."""
        return {h.ticker: h.weight for h in self.holdings}


class RiskMetrics(_FiniteModel):
    """Portfolio return, tail-risk (non-negative daily VaR/CVaR fractions), and concentration metrics."""

    annualized_return: float
    annualized_vol: float
    sharpe_ratio: float
    sortino_ratio: float
    max_drawdown: float
    max_drawdown_duration_days: int
    var_95_hist: float
    cvar_95_hist: float
    var_99_hist: float
    cvar_99_hist: float
    var_95_cf: float
    skewness: float
    excess_kurtosis: float
    beta: float
    tracking_error: float
    information_ratio: float
    hhi_concentration: float
    effective_n: float
    sector_weights: dict[str, float]


class PositionLiquidity(_FiniteModel):
    """Microstructure liquidity and FTSE EM investability profile for one holding."""

    ticker: str
    sector: str
    weight: float
    position_value_vnd: float
    adv_vnd: float
    max_daily_exit_vnd: float
    days_to_liquidate_normal: float
    days_to_liquidate_hose_stress: float
    market_impact_bps: float
    free_float_pct: float
    foreign_room_left_pct: float
    ftse_em_ready: bool
    illiquid: bool = False


class LiquidityMetrics(_FiniteModel):
    """Aggregated liquidity horizon, cost drag, and FTSE EM investability score."""

    positions: list[PositionLiquidity]
    weighted_dtl_normal: float
    weighted_dtl_stress: float
    max_position_dtl_normal: float
    max_position_dtl_stress: float
    pct_liquidated_in_1d: float
    pct_liquidated_in_5d: float
    ftse_investable_weight_pct: float
    estimated_annual_cost_drag_bps: float
    liquidity_grade: Literal["A", "B", "C", "D"]


class CostSensitivityPoint(_FiniteModel):
    """Net return and Sharpe evaluation at a candidate round-trip transaction cost level."""

    tc_bps_round_trip: float
    annual_cost_drag: float
    net_annual_return: float
    net_sharpe: float


class ValidationMetrics(_FiniteModel):
    """Anti-overfit statistical validation (PSR, DSR, MinTRL) and transaction cost grid."""

    num_trials: int
    observed_daily_sharpe: float
    expected_max_daily_sharpe: float
    psr: float
    dsr: float
    min_trl_years: float | None = None
    base_tc_bps: float
    net_annual_return_at_base_tc: float
    net_sharpe_at_base_tc: float
    tc_sensitivity: list[CostSensitivityPoint]
    gate_verdict: Literal["PASS", "WARN", "FAIL"]


class StressScenarioResult(_FiniteModel):
    """Impact assessment of one historical or hypothetical Vietnam market shock."""

    scenario_id: str
    name: str
    description: str
    portfolio_impact_pct: float
    estimated_loss_vnd: float
    stressed_aum_vnd: float
    worst_holding_ticker: str
    worst_holding_impact_pct: float
    estimated_exit_days_under_stress: float


class TimeSeriesPoint(_FiniteModel):
    """Single observation for cumulative performance and drawdown charting."""

    date: str
    portfolio_cum_return: float
    benchmark_cum_return: float
    portfolio_drawdown: float


class AuditReport(_FiniteModel):
    """Complete institutional diagnostic report for a Vietnam equity portfolio."""

    generated_at: str
    data_source: str
    period_start: str
    period_end: str
    observations: int
    portfolio: PortfolioInput
    risk: RiskMetrics
    liquidity: LiquidityMetrics
    validation: ValidationMetrics
    stress_tests: list[StressScenarioResult]
    time_series: list[TimeSeriesPoint]
    actionable_recommendations: list[str]
    warnings: list[str]


class CompareRequest(BaseModel):
    """Input payload for comparing a baseline portfolio against an optional or auto-rebalanced candidate."""

    baseline: PortfolioInput
    candidate: PortfolioInput | None = None
    auto_ftse_rebalance: bool = True
    max_single_weight: float = Field(default=0.20, gt=0.05, le=1.0)
    min_effective_n: float = Field(default=5.0, ge=1.0, le=16.0)
    max_turnover: float = Field(default=1.5, ge=0.0, le=100.0)


class ComparisonDelta(_FiniteModel):
    """Headline quantitative deltas (candidate minus baseline)."""

    delta_annualized_return: float
    delta_annualized_vol: float
    delta_net_sharpe: float
    delta_max_drawdown: float
    delta_ftse_investable_weight_pct: float
    delta_weighted_dtl_stress_days: float
    delta_annual_cost_drag_bps: float
    delta_bond_crunch_loss_vnd: float
    delta_effective_n: float
    delta_dsr: float


class ComparisonReport(_FiniteModel):
    """Side-by-side audit comparison of baseline and candidate portfolios."""

    generated_at: str
    baseline: AuditReport
    candidate: AuditReport
    deltas: ComparisonDelta
    summary_highlights: list[str]
