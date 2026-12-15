"""Historical and hypothetical Vietnam macro & HOSE microstructure stress-testing engine."""

from __future__ import annotations

from dataclasses import dataclass

from vn_em_risk_pulse.data_provider import StockMetadata
from vn_em_risk_pulse.models import (
    LiquidityMetrics,
    PortfolioInput,
    RiskMetrics,
    StressScenarioResult,
    finite_float,
)


@dataclass(frozen=True)
class _ScenarioSpec:
    scenario_id: str
    name: str
    description: str
    sector_shocks: dict[str, float]
    default_shock: float
    exit_multiplier: float
    use_max_position_dtl: bool = False


_VN_SCENARIOS: tuple[_ScenarioSpec, ...] = (
    _ScenarioSpec(
        scenario_id="2022_bond_margin_crunch",
        name="2022 Bond & Margin Liquidity Crunch",
        description=(
            "Severe domestic credit contraction, real-estate bond rollover stress, "
            "and cross-collateral broker margin liquidation across HOSE."
        ),
        sector_shocks={
            "Real Estate": -0.38,
            "Financials": -0.35,
            "Materials": -0.30,
            "Banking": -0.24,
            "Consumer Discretionary": -0.22,
            "Technology": -0.16,
            "Consumer Staples": -0.15,
            "Utilities": -0.14,
        },
        default_shock=-0.22,
        exit_multiplier=1.0,
    ),
    _ScenarioSpec(
        scenario_id="foreign_em_outflow",
        name="Foreign EM Rebalance / Passive Fund Outflow",
        description=(
            "Sudden global EM risk-off episode triggering ETF/passive outflows "
            "concentrated in FTSE EM-eligible mega-caps and liquid financials."
        ),
        sector_shocks={
            "Financials": -0.18,
            "Banking": -0.15,
            "Materials": -0.15,
            "Real Estate": -0.14,
            "Technology": -0.13,
            "Consumer Staples": -0.12,
            "Consumer Discretionary": -0.12,
            "Utilities": -0.08,
        },
        default_shock=-0.12,
        exit_multiplier=0.75,
    ),
    _ScenarioSpec(
        scenario_id="vnd_rate_hike_shock",
        name="VND Depreciation & Rate Hike Shock",
        description=(
            "USD/VND pressure prompts SBV liquidity sterilization and OMO/policy rate hikes, "
            "compressing leveraged real estate and valuation multiples."
        ),
        sector_shocks={
            "Real Estate": -0.22,
            "Financials": -0.18,
            "Consumer Discretionary": -0.15,
            "Banking": -0.14,
            "Materials": -0.12,
            "Consumer Staples": -0.08,
            "Utilities": -0.06,
            "Technology": -0.05,
        },
        default_shock=-0.12,
        exit_multiplier=0.85,
    ),
    _ScenarioSpec(
        scenario_id="hose_limit_down_crash",
        name="Correlation-to-1 Systemic Tail Crash (3x HOSE -7% Floors)",
        description=(
            "Pairwise equity correlations spike to 1.0; all holdings hit three consecutive "
            "HOSE -7% floor limits with severe order-book bid evaporation."
        ),
        sector_shocks={},
        default_shock=-0.21,
        exit_multiplier=1.5,
        use_max_position_dtl=True,
    ),
)


def run_vn_stress_tests(
    portfolio: PortfolioInput,
    metadata: dict[str, StockMetadata],
    risk: RiskMetrics,
    liquidity: LiquidityMetrics | None = None,
) -> list[StressScenarioResult]:
    """Run deterministic Vietnam stress scenarios and evaluate portfolio losses."""
    # Scale residual idiosyncratic vulnerability slightly if beta is elevated on macro shocks
    _ = risk  # reserved for future dynamic beta-scaled stress extensions
    base_weighted_dtl = liquidity.weighted_dtl_stress if liquidity is not None else 1.0
    base_max_dtl = liquidity.max_position_dtl_stress if liquidity is not None else 1.0

    results: list[StressScenarioResult] = []
    for spec in _VN_SCENARIOS:
        port_impact = 0.0
        worst_ticker = portfolio.holdings[0].ticker
        worst_impact = 0.0

        for holding in portfolio.holdings:
            sector = metadata[holding.ticker].sector if holding.ticker in metadata else "Other"
            shock = spec.sector_shocks.get(sector, spec.default_shock)
            port_impact += holding.weight * shock
            if shock < worst_impact:
                worst_impact = shock
                worst_ticker = holding.ticker

        loss_vnd = max(0.0, -port_impact * portfolio.aum_vnd)
        stressed_aum = max(0.0, portfolio.aum_vnd - loss_vnd)
        base_dtl = base_max_dtl if spec.use_max_position_dtl else base_weighted_dtl
        est_exit_days = finite_float(base_dtl * spec.exit_multiplier, 0.0)

        results.append(
            StressScenarioResult(
                scenario_id=spec.scenario_id,
                name=spec.name,
                description=spec.description,
                portfolio_impact_pct=finite_float(port_impact, 0.0),
                estimated_loss_vnd=finite_float(loss_vnd, 0.0),
                stressed_aum_vnd=finite_float(stressed_aum, 0.0),
                worst_holding_ticker=worst_ticker,
                worst_holding_impact_pct=finite_float(worst_impact, 0.0),
                estimated_exit_days_under_stress=est_exit_days,
            )
        )

    return results
