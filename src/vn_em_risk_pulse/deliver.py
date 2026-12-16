"""One-command Tier-1 B2B client delivery pack generator (`vn-risk-pulse deliver`)."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Literal

from vn_em_risk_pulse.comparator import compare_portfolios, suggest_ftse_rebalance
from vn_em_risk_pulse.io_utils import load_portfolio_file
from vn_em_risk_pulse.models import AuditReport, ComparisonReport
from vn_em_risk_pulse.reporter import render_comparison_html, render_html_report
from vn_em_risk_pulse.site_config import load_site_config


def _render_executive_brief(client_name: str, comp: ComparisonReport) -> str:
    b = comp.baseline
    c = comp.candidate
    d = comp.deltas
    b_crunch = next((s for s in b.stress_tests if s.scenario_id == "2022_bond_margin_crunch"), None)
    c_crunch = next((s for s in c.stress_tests if s.scenario_id == "2022_bond_margin_crunch"), None)
    b_loss_bn = (b_crunch.estimated_loss_vnd / 1e9) if b_crunch else 0.0
    c_loss_bn = (c_crunch.estimated_loss_vnd / 1e9) if c_crunch else 0.0

    lines = [
        f"# Executive Risk Brief — {client_name}",
        "",
        f"- **Generated:** `{comp.generated_at}` | **AUM:** {b.portfolio.aum_vnd / 1e9:,.2f}B VND | **Source:** `{b.data_source}`",
        "",
        "## Bản Tóm Tắt Điều Hành (Tiếng Việt)",
        "",
        f"- **Tình trạng hiện tại:** Độ sẵn sàng FTSE EM đạt **{b.liquidity.ftse_investable_weight_pct:.1f}%**, xếp hạng thanh khoản **Grade {b.liquidity.liquidity_grade}** (thoát hàng khi HOSE -7% mất `{b.liquidity.weighted_dtl_stress:.2f}` ngày), tổng chi phí ẩn ước tính **`{b.liquidity.estimated_annual_cost_drag_bps:.1f}` bps/năm**, Net Sharpe **`{b.validation.net_sharpe_at_base_tc:.2f}`**, cổng chống overfit **`{b.validation.gate_verdict}`** (`DSR = {b.validation.dsr:.3f}`).",
        f"- **Phương án Tái cân bằng chuẩn FTSE:** Nâng FTSE EM lên **{c.liquidity.ftse_investable_weight_pct:.1f}%**, giảm chi phí ẩn xuống **`{c.liquidity.estimated_annual_cost_drag_bps:.1f}` bps/năm** (`{d.delta_annual_cost_drag_bps:+.1f} bps`), Net Sharpe đạt **`{c.validation.net_sharpe_at_base_tc:.2f}`** (`{d.delta_net_sharpe:+.2f}`), độ phân tán Effective N nâng lên **`{c.risk.effective_n:.2f}`**, và mức lỗ kịch bản 2022 Bond Crunch giảm từ **{b_loss_bn:,.2f} tỷ -> {c_loss_bn:,.2f} tỷ VND**.",
        "",
        "## Executive Diagnostic Summary (English)",
        "",
        f"- **Baseline Diagnostics:** FTSE EM readiness **{b.liquidity.ftse_investable_weight_pct:.1f}%**, Liquidity **Grade {b.liquidity.liquidity_grade}** (`{b.liquidity.weighted_dtl_stress:.2f}d` under HOSE -7% stress), total cost drag **`{b.liquidity.estimated_annual_cost_drag_bps:.1f}` bps/yr**, Net Sharpe **`{b.validation.net_sharpe_at_base_tc:.2f}`**, Overfit Gate **`{b.validation.gate_verdict}`** (`DSR = {b.validation.dsr:.3f}`).",
        f"- **FTSE-Rebalanced Candidate:** FTSE EM readiness **{c.liquidity.ftse_investable_weight_pct:.1f}%** (`{d.delta_ftse_investable_weight_pct:+.1f}%`), total cost drag **`{c.liquidity.estimated_annual_cost_drag_bps:.1f}` bps/yr** (`{d.delta_annual_cost_drag_bps:+.1f} bps`), Net Sharpe **`{c.validation.net_sharpe_at_base_tc:.2f}`**, Effective N **`{c.risk.effective_n:.2f}`**, and 2022 Bond & Margin Crunch loss **{b_loss_bn:,.2f}B -> {c_loss_bn:,.2f}B VND** (`{d.delta_bond_crunch_loss_vnd / 1e9:+.2f}B`).",
        "",
        "## Top Actionable Recommendations",
    ]
    for rec in b.actionable_recommendations:
        lines.append(f"- {rec}")
    lines.extend(
        [
            "",
            "---",
            "*Disclaimer: Quantitative risk diagnostic tooling only; does not constitute licensed investment advice under Vietnam Law on Securities 54/2019/QH14.*",
        ]
    )
    return "\n".join(lines) + "\n"


def _render_sow_draft(client_name: str, comp: ComparisonReport, fee_usd: float) -> str:
    cfg = load_site_config()
    today = date.today().isoformat()
    deposit = fee_usd * 0.5
    final_pay = fee_usd - deposit
    aum_bn = comp.baseline.portfolio.aum_vnd / 1e9

    return f"""# Statement of Work (SOW): Tier-1 Portfolio Risk & Liquidity Software Audit

- **Provider:** {cfg.owner_display_name} (`{cfg.owner_handle}`)
- **Client:** {client_name}
- **Effective Date:** {today}
- **Engine Reference:** `vn-em-risk-pulse` ({cfg.repo_url})

## 1. Scope of Engineering Deliverables (Strictly Non-Advisory Software)

Provider delivers a deterministic, reproducible quantitative diagnostic software package calibrated to Client's anonymized portfolio (`{aum_bn:,.2f}B VND` baseline, `{len(comp.baseline.portfolio.holdings)}` holdings):
1. `01-risk-audit.html` & `05-raw-audit.json` (Tail VaR/CVaR, HOSE ±7% stress DTL, FTSE EM readiness, PSR/DSR/MinTRL).
2. `02-before-after-ftse.html` & `06-raw-comparison.json` (Automated Before-vs-After FTSE rebalance comparison).
3. `03-executive-brief-vi-en.md` (Bilingual 1-page management brief) & 60-minute technical walkthrough.

## 2. Commercial Schedule & Cashflow Gate

- **Fixed Engineering Fee:** **USD {fee_usd:,.0f}**
- **Payment Schedule:**
  - **50% Upfront Deposit (USD {deposit:,.0f}):** Payable upon SOW signature prior to pipeline execution.
  - **50% Final Milestone (USD {final_pay:,.0f}):** Payable within 5 business days after artifact bundle delivery.

## 3. Mandatory Legal & Regulatory Firewalls

1. **Non-Advisory Software Scope (Law on Securities 54/2019/QH14):** Provider supplies quantitative diagnostic engineering tools only. Nothing delivered constitutes licensed securities investment advisory (*tư vấn đầu tư chứng khoán*), discretionary portfolio management, or brokerage solicitation.
2. **Intellectual Property Split:** Open-core engine remains MIT licensed; Client owns delivered report outputs (`01`–`06`) and Client-specific configs upon full payment; Provider retains reusable quantitative libraries.
3. **Decree 363/2026/NĐ-CP & Decree 13/2023/ND-CP PDPL Compliance:** Market prices are sourced strictly from Client-owned local broker CSVs/APIs (`--source csv --prices-dir`) or deterministic reference models. Zero investor PII or KYC data is ingested or retained.
4. **No Performance Warranty:** Historical and simulated metrics carry zero guarantee of future investment returns or real-market execution fills.
5. **Objective Acceptance & Liability Cap:** Acceptance depends solely on deterministic `allow_nan=False` schema compliance, passing test suite verification, and bundle delivery. Aggregate vendor liability shall not exceed total fees actually paid (USD {fee_usd:,.0f}).
"""


def deliver_client_package(
    client_name: str,
    holdings_path: Path,
    out_dir: Path,
    metadata_file: Path | None = None,
    prices_dir: Path | None = None,
    data_source: Literal["offline", "vnstock", "csv"] = "offline",
    num_trials: int = 20,
    tc_bps_round_trip: float = 40.0,
    turnover: float = 2.0,
    fee_usd: float = 2_000.0,
) -> tuple[AuditReport, ComparisonReport]:
    """Run baseline audit + auto FTSE comparison and emit complete numbered B2B delivery pack."""
    out_dir.mkdir(parents=True, exist_ok=True)
    baseline = load_portfolio_file(
        holdings_path,
        name=client_name,
        data_source=data_source,
        prices_dir=str(prices_dir) if prices_dir is not None else None,
        metadata_file=str(metadata_file) if metadata_file is not None else None,
        num_trials=num_trials,
        tc_bps_round_trip=tc_bps_round_trip,
        annualized_turnover=turnover,
    )
    candidate = suggest_ftse_rebalance(baseline)
    comp = compare_portfolios(baseline, candidate)

    (out_dir / "01-risk-audit.html").write_text(render_html_report(comp.baseline), encoding="utf-8")
    (out_dir / "02-before-after-ftse.html").write_text(render_comparison_html(comp), encoding="utf-8")
    (out_dir / "03-executive-brief-vi-en.md").write_text(
        _render_executive_brief(client_name, comp), encoding="utf-8"
    )
    (out_dir / "04-sow-contract-draft.md").write_text(
        _render_sow_draft(client_name, comp, fee_usd=fee_usd), encoding="utf-8"
    )
    (out_dir / "05-raw-audit.json").write_text(
        json.dumps(comp.baseline.model_dump(mode="json"), indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    (out_dir / "06-raw-comparison.json").write_text(
        json.dumps(comp.model_dump(mode="json"), indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    return comp.baseline, comp
