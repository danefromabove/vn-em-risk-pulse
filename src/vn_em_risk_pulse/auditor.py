"""End-to-end Vietnam EM portfolio audit orchestrator and deterministic rules engine."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from vn_em_risk_pulse.data_provider import OfflineVNDataProvider, get_data_provider
from vn_em_risk_pulse.io_utils import load_metadata_csv
from vn_em_risk_pulse.liquidity_engine import compute_liquidity_metrics
from vn_em_risk_pulse.models import (
    AuditReport,
    LiquidityMetrics,
    PortfolioInput,
    RiskMetrics,
    StressScenarioResult,
    ValidationMetrics,
)
from vn_em_risk_pulse.risk_engine import (
    compute_asset_annualized_vols,
    compute_portfolio_returns,
    compute_risk_metrics,
)
from vn_em_risk_pulse.stress_engine import run_vn_stress_tests
from vn_em_risk_pulse.validation_engine import compute_validation_metrics


def _build_diagnostics(
    portfolio: PortfolioInput,
    risk: RiskMetrics,
    liquidity: LiquidityMetrics,
    validation: ValidationMetrics,
    stress_tests: list[StressScenarioResult],
) -> tuple[list[str], list[str]]:
    warnings: list[str] = []
    recs: list[str] = []

    max_holding = max(portfolio.holdings, key=lambda h: h.weight)
    if max_holding.weight >= 0.35:
        warnings.append(
            f"Single-stock concentration alert: {max_holding.ticker} is {max_holding.weight:.1%} of AUM "
            f"(Effective N = {risk.effective_n:.2f})."
        )
        recs.append(
            f"Cap single-name exposure on {max_holding.ticker} below 20% to bring Effective N >= 5.0 "
            "and dampen idiosyncratic HOSE limit-down risk."
        )

    if risk.sector_weights:
        top_sector, top_sec_w = max(risk.sector_weights.items(), key=lambda kv: kv[1])
        if top_sec_w >= 0.45:
            warnings.append(
                f"Sector crowding alert: {top_sector} accounts for {top_sec_w:.1%} of portfolio weight."
            )
            recs.append(
                f"Rebalance at least {max(0.0, (top_sec_w - 0.35)):.1%} out of {top_sector} into uncorrelated "
                "VN30 sectors (Consumer Staples / Utilities / Technology)."
            )

    illiquid_tickers = [p.ticker for p in liquidity.positions if p.illiquid]
    if illiquid_tickers:
        warnings.append(
            f"Zero-ADV illiquid position(s) detected: {', '.join(illiquid_tickers)} (Grade D liquidity)."
        )
        recs.append(
            f"Replace zero-ADV position(s) ({', '.join(illiquid_tickers)}) with liquid VN30 constituents "
            "exceeding 50B VND ADV."
        )
    elif liquidity.weighted_dtl_stress > 3.0 or liquidity.liquidity_grade in {"C", "D"}:
        warnings.append(
            f"Liquidity horizon stretched under HOSE -7% stress: weighted DTL = "
            f"{liquidity.weighted_dtl_stress:.2f} days (Grade {liquidity.liquidity_grade})."
        )
        recs.append(
            "Trim position sizes or raise AUM liquidity floor so stressed 5-day liquidation exceeds 90%."
        )

    if liquidity.ftse_investable_weight_pct < 70.0:
        non_ftse = [p.ticker for p in liquidity.positions if not p.ftse_em_ready]
        warnings.append(
            f"Only {liquidity.ftse_investable_weight_pct:.1f}% of AUM qualifies as FTSE EM investable "
            f"(blocked/constrained: {', '.join(non_ftse)})."
        )
        recs.append(
            f"Rotate FTSE-blocked names ({', '.join(non_ftse)}) into open-room, >=15% free-float "
            "FTSE Secondary EM candidates if targeting foreign passive inflows."
        )

    if validation.gate_verdict == "FAIL":
        warnings.append(
            f"Anti-overfit validation gate FAILED (DSR = {validation.dsr:.3f}, "
            f"Net Sharpe @ {validation.base_tc_bps:.0f} bps = {validation.net_sharpe_at_base_tc:.2f})."
        )
        recs.append(
            f"Reduce strategy trial overfitting (currently {validation.num_trials} trials), lower turnover "
            f"from {portfolio.annualized_turnover:.1f}x, or collect longer live out-of-sample evidence."
        )
    elif validation.gate_verdict == "WARN":
        recs.append(
            f"Validation gate is WARN (DSR = {validation.dsr:.3f}): freeze parameters out-of-sample "
            "until DSR clears 0.95."
        )

    worst_stress = min(stress_tests, key=lambda s: s.portfolio_impact_pct)
    if worst_stress.portfolio_impact_pct <= -0.25:
        warnings.append(
            f"Severe drawdown vulnerability in '{worst_stress.name}': "
            f"{worst_stress.portfolio_impact_pct:.1%} ({worst_stress.estimated_loss_vnd / 1e9:,.2f}B VND)."
        )
        recs.append(
            "Introduce VN30 futures dynamic beta hedging or defensive cash buffer to cap stress loss within -20%."
        )

    if not recs:
        recs.append(
            "Portfolio passes institutional liquidity and concentration thresholds; monitor monthly VN30 "
            "foreign-room shifts and FTSE rebalance tracking error."
        )

    return warnings, recs


def run_portfolio_audit(
    portfolio: PortfolioInput,
    n_days: int = 756,
    seed: int = 20260921,
) -> AuditReport:
    """Execute full tail-risk, HOSE liquidity, statistical DSR, and macro stress audit."""
    provider = get_data_provider(portfolio.data_source, prices_dir=portfolio.prices_dir)
    tickers = [h.ticker for h in portfolio.holdings]
    if isinstance(provider, OfflineVNDataProvider):
        dataset = provider.load(tickers, n_days=n_days, seed=seed)
    else:
        dataset = provider.load(tickers)

    merged_metadata = dict(dataset.metadata)
    if portfolio.metadata_file:
        merged_metadata.update(load_metadata_csv(Path(portfolio.metadata_file)))

    weights = portfolio.weight_map()
    port_rets = compute_portfolio_returns(dataset.prices, weights)
    bench_rets = dataset.benchmark_prices.pct_change().dropna()
    asset_vols = compute_asset_annualized_vols(dataset.prices)

    risk, time_series = compute_risk_metrics(
        portfolio_returns=port_rets,
        benchmark_returns=bench_rets,
        weights=weights,
        metadata=merged_metadata,
    )
    liquidity = compute_liquidity_metrics(
        portfolio=portfolio,
        metadata=merged_metadata,
        asset_vols=asset_vols,
    )
    validation = compute_validation_metrics(
        portfolio_returns=port_rets,
        num_trials=portfolio.num_trials,
        base_tc_bps=portfolio.tc_bps_round_trip,
        annualized_turnover=portfolio.annualized_turnover,
    )
    stress_tests = run_vn_stress_tests(
        portfolio=portfolio,
        metadata=merged_metadata,
        risk=risk,
        liquidity=liquidity,
    )
    warnings, recs = _build_diagnostics(
        portfolio=portfolio,
        risk=risk,
        liquidity=liquidity,
        validation=validation,
        stress_tests=stress_tests,
    )

    return AuditReport(
        generated_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        data_source=dataset.source,
        period_start=dataset.period_start,
        period_end=dataset.period_end,
        observations=len(port_rets),
        portfolio=portfolio,
        risk=risk,
        liquidity=liquidity,
        validation=validation,
        stress_tests=stress_tests,
        time_series=time_series,
        actionable_recommendations=recs,
        warnings=warnings,
    )
