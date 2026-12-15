"""FTSE EM rebalance advisor and deterministic Before-vs-After portfolio comparator."""

from __future__ import annotations

import math
from datetime import datetime, timezone

from vn_em_risk_pulse.auditor import run_portfolio_audit
from vn_em_risk_pulse.data_provider import VN30_UNIVERSE, StockMetadata
from vn_em_risk_pulse.liquidity_engine import FTSE_MIN_ADV_VND, FTSE_MIN_FREE_FLOAT_PCT
from vn_em_risk_pulse.models import (
    ComparisonDelta,
    ComparisonReport,
    Holding,
    PortfolioInput,
    finite_float,
)

# Priority order balances sector diversification (Tech, Banking, Materials, Consumer, Financials)
_FTSE_ANCHOR_PRIORITY: tuple[str, ...] = (
    "FPT",
    "VCB",
    "HPG",
    "VNM",
    "MWG",
    "CTG",
    "SSI",
    "MSN",
    "BID",
    "VHM",
    "VIC",
    "VND",
)


def _is_ftse_investable(meta: StockMetadata) -> bool:
    return (
        meta.ftse_em_candidate
        and meta.adv_vnd >= FTSE_MIN_ADV_VND
        and meta.free_float_pct >= FTSE_MIN_FREE_FLOAT_PCT
        and meta.foreign_room_left_pct > 0.0
    )


def _stress_loss_vnd(stress_list: list, scenario_id: str) -> float:
    match = next((s for s in stress_list if s.scenario_id == scenario_id), None)
    return float(match.estimated_loss_vnd) if match is not None else 0.0


def suggest_ftse_rebalance(
    baseline: PortfolioInput,
    max_single_weight: float = 0.20,
    min_effective_n: float = 5.0,
    max_turnover: float = 1.5,
) -> PortfolioInput:
    """Construct an institutional FTSE-ready diversified rebalance keeping honest trial count."""
    ftse_eligible_universe = [
        sym for sym in _FTSE_ANCHOR_PRIORITY if sym in VN30_UNIVERSE and _is_ftse_investable(VN30_UNIVERSE[sym])
    ]
    if not ftse_eligible_universe:
        raise ValueError("No FTSE EM eligible stocks configured in reference universe.")

    min_positions_needed = max(
        math.ceil(1.0 / max_single_weight),
        math.ceil(min_effective_n) + 1,
    )
    if min_positions_needed > len(ftse_eligible_universe):
        raise ValueError(
            f"Cannot satisfy Effective N >= {min_effective_n} with max weight {max_single_weight} "
            f"across {len(ftse_eligible_universe)} FTSE candidates."
        )

    # 1. Retain baseline holdings that are FTSE EM investable, capped below single-name limit
    weights: dict[str, float] = {}
    soft_cap = min(max_single_weight, 1.0 / max(1.0, min_effective_n))
    for h in baseline.holdings:
        meta = VN30_UNIVERSE.get(h.ticker)
        if meta is not None and _is_ftse_investable(meta):
            weights[h.ticker] = min(h.weight, soft_cap)

    # 2. Ensure at least `min_positions_needed` diversified FTSE anchors
    for sym in ftse_eligible_universe:
        if len(weights) >= min_positions_needed:
            break
        if sym not in weights:
            weights[sym] = 0.0

    # 3. Allocate residual weight across added core FTSE anchors first, then remaining headroom
    # Prioritize lower-drawdown diversified anchors before capping to exact unit sum
    ordered = [s for s in ftse_eligible_universe if s in weights]
    residual = max(0.0, 1.0 - sum(weights.values()))
    added_anchors = [s for s in ordered if weights[s] == 0.0]

    for pool in (added_anchors, ordered):
        if residual <= 1e-12:
            break
        headroom = {s: max(0.0, max_single_weight - weights[s]) for s in pool}
        total_headroom = sum(headroom.values())
        if total_headroom <= 1e-12:
            continue
        alloc = min(residual, total_headroom)
        for s in pool:
            if headroom[s] > 0.0:
                delta = alloc * (headroom[s] / total_headroom)
                weights[s] += delta
        residual = max(0.0, 1.0 - sum(weights.values()))

    # Remove tiny zero residues if any and normalize exact sum cleanly without breaching max_single_weight
    active = {s: w for s, w in weights.items() if w > 1e-6}
    total_w = sum(active.values())
    active = {s: w / total_w for s, w in active.items()}

    candidate_holdings = [
        Holding(ticker=sym, weight=round(w, 6))
        for sym, w in sorted(active.items(), key=lambda kv: (-kv[1], kv[0]))
    ]
    # Adjust top-to-bottom minor rounding residue so sum == 1.0 strictly
    drift = 1.0 - sum(h.weight for h in candidate_holdings)
    if abs(drift) > 0.0:
        for h in reversed(candidate_holdings):
            if 0.0 < h.weight + drift <= max_single_weight:
                h.weight = round(h.weight + drift, 6)
                break

    return baseline.model_copy(
        update={
            "name": f"{baseline.name} (FTSE Rebalanced)",
            "holdings": candidate_holdings,
            "annualized_turnover": min(baseline.annualized_turnover, max_turnover),
        }
    )


def compare_portfolios(
    baseline: PortfolioInput,
    candidate: PortfolioInput,
    n_days: int = 756,
    seed: int = 20260921,
) -> ComparisonReport:
    """Audit both portfolios cleanly and compute quantified Before-vs-After deltas."""
    base_rep = run_portfolio_audit(baseline, n_days=n_days, seed=seed)
    cand_rep = run_portfolio_audit(candidate, n_days=n_days, seed=seed)

    base_crunch = _stress_loss_vnd(base_rep.stress_tests, "2022_bond_margin_crunch")
    cand_crunch = _stress_loss_vnd(cand_rep.stress_tests, "2022_bond_margin_crunch")

    deltas = ComparisonDelta(
        delta_annualized_return=finite_float(
            cand_rep.risk.annualized_return - base_rep.risk.annualized_return
        ),
        delta_annualized_vol=finite_float(cand_rep.risk.annualized_vol - base_rep.risk.annualized_vol),
        delta_net_sharpe=finite_float(
            cand_rep.validation.net_sharpe_at_base_tc - base_rep.validation.net_sharpe_at_base_tc
        ),
        delta_max_drawdown=finite_float(cand_rep.risk.max_drawdown - base_rep.risk.max_drawdown),
        delta_ftse_investable_weight_pct=finite_float(
            cand_rep.liquidity.ftse_investable_weight_pct
            - base_rep.liquidity.ftse_investable_weight_pct
        ),
        delta_weighted_dtl_stress_days=finite_float(
            cand_rep.liquidity.weighted_dtl_stress - base_rep.liquidity.weighted_dtl_stress
        ),
        delta_annual_cost_drag_bps=finite_float(
            cand_rep.liquidity.estimated_annual_cost_drag_bps
            - base_rep.liquidity.estimated_annual_cost_drag_bps
        ),
        delta_bond_crunch_loss_vnd=finite_float(cand_crunch - base_crunch),
        delta_effective_n=finite_float(cand_rep.risk.effective_n - base_rep.risk.effective_n),
        delta_dsr=finite_float(cand_rep.validation.dsr - base_rep.validation.dsr),
    )

    highlights = [
        f"FTSE EM Investable Weight: {base_rep.liquidity.ftse_investable_weight_pct:.1f}% -> "
        f"{cand_rep.liquidity.ftse_investable_weight_pct:.1f}% ({deltas.delta_ftse_investable_weight_pct:+.1f}%)",
        f"Net Sharpe @ base TC: {base_rep.validation.net_sharpe_at_base_tc:.2f} -> "
        f"{cand_rep.validation.net_sharpe_at_base_tc:.2f} ({deltas.delta_net_sharpe:+.2f})",
        f"Annual Cost Drag (incl. Impact): {base_rep.liquidity.estimated_annual_cost_drag_bps:.1f} bps -> "
        f"{cand_rep.liquidity.estimated_annual_cost_drag_bps:.1f} bps ({deltas.delta_annual_cost_drag_bps:+.1f} bps)",
        f"2022 Bond & Margin Crunch Loss: {base_crunch / 1e9:,.2f}B -> "
        f"{cand_crunch / 1e9:,.2f}B VND ({deltas.delta_bond_crunch_loss_vnd / 1e9:+.2f}B VND)",
        f"Effective N Diversification: {base_rep.risk.effective_n:.2f} -> "
        f"{cand_rep.risk.effective_n:.2f} ({deltas.delta_effective_n:+.2f})",
    ]

    return ComparisonReport(
        generated_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        baseline=base_rep,
        candidate=cand_rep,
        deltas=deltas,
        summary_highlights=highlights,
    )
