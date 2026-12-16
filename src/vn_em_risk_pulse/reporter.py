"""Markdown and XSS-safe standalone HTML executive audit report generators."""

from __future__ import annotations

import html

from vn_em_risk_pulse.models import AuditReport, ComparisonReport


def _esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def _fmt_bn(vnd: float) -> str:
    return f"{vnd / 1_000_000_000.0:,.2f}B VND"


def render_markdown_report(report: AuditReport) -> str:
    """Render an institutional audit pack in GitHub-Flavored Markdown."""
    p = report.portfolio
    r = report.risk
    liq = report.liquidity
    val = report.validation
    min_trl = f"{val.min_trl_years:.2f} yrs" if val.min_trl_years is not None else "N/A (non-positive SR)"

    lines: list[str] = [
        f"# VN EM Risk Pulse Audit: {p.name}",
        "",
        f"- **Generated:** `{report.generated_at}` | **Source:** `{report.data_source}` | "
        f"**Window:** `{report.period_start}` -> `{report.period_end}` ({report.observations} trading days)",
        f"- **AUM:** {_fmt_bn(p.aum_vnd)} | **Benchmark:** `{p.benchmark}` | "
        f"**Validation Verdict:** **{val.gate_verdict}** | **Liquidity Grade:** **{liq.liquidity_grade}**",
        "",
        "## 1. Executive Scorecard",
        "",
        "| Metric | Value | Benchmark / Gate Context |",
        "| --- | ---: | --- |",
        f"| Annualized Return (Gross) | {r.annualized_return:.2%} | Turnover {p.annualized_turnover:.1f}x/yr |",
        f"| Annualized Volatility | {r.annualized_vol:.2%} | Beta vs {p.benchmark}: {r.beta:.2f} |",
        f"| Gross Sharpe / Sortino | {r.sharpe_ratio:.2f} / {r.sortino_ratio:.2f} | Rf = 4.50% |",
        f"| Net Annual Return @ {val.base_tc_bps:.0f} bps | {val.net_annual_return_at_base_tc:.2%} | Net Sharpe: {val.net_sharpe_at_base_tc:.2f} |",
        f"| Max Drawdown (Duration) | {r.max_drawdown:.2%} ({r.max_drawdown_duration_days}d) | Calmar proxy: {(r.annualized_return / abs(r.max_drawdown)) if r.max_drawdown < 0 else 0.0:.2f} |",
        f"| Hist VaR 95% / CVaR 95% (1d) | {r.var_95_hist:.2%} / {r.cvar_95_hist:.2%} | Cornish-Fisher 95%: {r.var_95_cf:.2%} |",
        f"| Deflated Sharpe Ratio (DSR) | {val.dsr:.3f} | {val.num_trials} trials (PSR: {val.psr:.3f}, MinTRL: {min_trl}) |",
        f"| FTSE EM Investable Share | {liq.ftse_investable_weight_pct:.1f}% | 5d Stress Exit: {liq.pct_liquidated_in_5d:.1f}% |",
        f"| Weighted DTL (Normal / HOSE -7%) | {liq.weighted_dtl_normal:.2f}d / {liq.weighted_dtl_stress:.2f}d | Cap: {p.adv_participation_cap:.0%} ADV |",
        f"| Concentration (HHI / Effective N) | {r.hhi_concentration:.3f} / {r.effective_n:.2f} | {len(p.holdings)} holdings |",
        "",
        "## 2. Position Microstructure & FTSE EM Readiness",
        "",
        "| Ticker | Sector | Weight | Value | ADV | DTL Normal | DTL Stress | Impact (bps) | FOL Left | FTSE Ready |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: |",
    ]
    for pos in liq.positions:
        lines.append(
            f"| {pos.ticker} | {pos.sector} | {pos.weight:.1%} | {_fmt_bn(pos.position_value_vnd)} | "
            f"{_fmt_bn(pos.adv_vnd)} | {pos.days_to_liquidate_normal:.2f}d | {pos.days_to_liquidate_hose_stress:.2f}d | "
            f"{pos.market_impact_bps:.1f} | {pos.foreign_room_left_pct:.1f}% | "
            f"{'YES' if pos.ftse_em_ready else 'NO'} |"
        )

    lines.extend(
        [
            "",
            "## 3. Transaction Cost Sensitivity Matrix",
            "",
            "| Round-Trip TC (bps) | Annual Drag | Net Annual Return | Net Sharpe |",
            "| ---: | ---: | ---: | ---: |",
        ]
    )
    for pt in val.tc_sensitivity:
        lines.append(
            f"| {pt.tc_bps_round_trip:.0f} | {pt.annual_cost_drag:.2%} | {pt.net_annual_return:.2%} | {pt.net_sharpe:.2f} |"
        )

    lines.extend(
        [
            "",
            "## 4. Vietnam Macro & HOSE Microstructure Stress Tests",
            "",
            "| Scenario | Portfolio Shock | Loss (VND) | Stressed AUM | Worst Holding | Stress Exit |",
            "| --- | ---: | ---: | ---: | --- | ---: |",
        ]
    )
    for st in report.stress_tests:
        lines.append(
            f"| {st.name} | {st.portfolio_impact_pct:.2%} | {_fmt_bn(st.estimated_loss_vnd)} | "
            f"{_fmt_bn(st.stressed_aum_vnd)} | {st.worst_holding_ticker} ({st.worst_holding_impact_pct:.1%}) | "
            f"{st.estimated_exit_days_under_stress:.2f}d |"
        )

    if report.warnings:
        lines.extend(["", "## 5. Risk Warnings"])
        for w in report.warnings:
            lines.append(f"- **WARNING:** {w}")

    lines.extend(["", "## 6. Actionable Recommendations"])
    for rec in report.actionable_recommendations:
        lines.append(f"- {rec}")

    lines.extend(
        [
            "",
            "---",
            "*Disclaimer: Quantitative risk diagnostic tooling for institutional/research decision support only; not licensed investment advice.*",
        ]
    )
    return "\n".join(lines) + "\n"


def render_html_report(report: AuditReport) -> str:
    """Render an XSS-safe standalone HTML5 B2B executive diagnostic report."""
    p = report.portfolio
    r = report.risk
    liq = report.liquidity
    val = report.validation
    verdict_cls = val.gate_verdict.lower()
    min_trl = f"{val.min_trl_years:.2f} yrs" if val.min_trl_years is not None else "N/A"

    pos_rows = "\n".join(
        f"<tr><td><strong>{_esc(pos.ticker)}</strong></td><td>{_esc(pos.sector)}</td>"
        f"<td class='num'>{pos.weight:.1%}</td><td class='num'>{_esc(_fmt_bn(pos.position_value_vnd))}</td>"
        f"<td class='num'>{_esc(_fmt_bn(pos.adv_vnd))}</td>"
        f"<td class='num'>{pos.days_to_liquidate_normal:.2f}d</td>"
        f"<td class='num'>{pos.days_to_liquidate_hose_stress:.2f}d</td>"
        f"<td class='num'>{pos.market_impact_bps:.1f}</td>"
        f"<td class='num'>{pos.foreign_room_left_pct:.1f}%</td>"
        f"<td><span class='pill {'pass' if pos.ftse_em_ready else 'fail'}'>"
        f"{'READY' if pos.ftse_em_ready else 'BLOCKED'}</span></td></tr>"
        for pos in liq.positions
    )

    tc_rows = "\n".join(
        f"<tr><td class='num'>{pt.tc_bps_round_trip:.0f} bps</td>"
        f"<td class='num'>{pt.annual_cost_drag:.2%}</td>"
        f"<td class='num'>{pt.net_annual_return:.2%}</td>"
        f"<td class='num'>{pt.net_sharpe:.2f}</td></tr>"
        for pt in val.tc_sensitivity
    )

    stress_rows = "\n".join(
        f"<tr><td><strong>{_esc(st.name)}</strong><div class='sub'>{_esc(st.description)}</div></td>"
        f"<td class='num neg'>{st.portfolio_impact_pct:.2%}</td>"
        f"<td class='num'>{_esc(_fmt_bn(st.estimated_loss_vnd))}</td>"
        f"<td class='num'>{_esc(_fmt_bn(st.stressed_aum_vnd))}</td>"
        f"<td>{_esc(st.worst_holding_ticker)} ({st.worst_holding_impact_pct:.1%})</td>"
        f"<td class='num'>{st.estimated_exit_days_under_stress:.2f}d</td></tr>"
        for st in report.stress_tests
    )

    warnings_html = (
        "<ul>" + "".join(f"<li>{_esc(w)}</li>" for w in report.warnings) + "</ul>"
        if report.warnings
        else "<p class='muted'>No critical risk threshold breaches flagged.</p>"
    )
    recs_html = "<ul>" + "".join(f"<li>{_esc(rec)}</li>" for rec in report.actionable_recommendations) + "</ul>"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>VN EM Risk Pulse Audit — {_esc(p.name)}</title>
<style>
  :root {{
    --bg: #0b1120; --card: #111827; --border: #1f2937; --text: #e5e7eb; --muted: #9ca3af;
    --accent: #38bdf8; --pass: #10b981; --warn: #f59e0b; --fail: #ef4444;
  }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: var(--bg); color: var(--text); margin: 0; padding: 32px; line-height: 1.5; }}
  .wrap {{ max-width: 1120px; margin: 0 auto; }}
  .hdr {{ display: flex; justify-content: space-between; align-items: flex-start; border-bottom: 1px solid var(--border); padding-bottom: 18px; margin-bottom: 24px; gap: 16px; flex-wrap: wrap; }}
  h1 {{ margin: 0 0 6px 0; font-size: 24px; color: #f9fafb; }}
  h2 {{ margin: 28px 0 12px 0; font-size: 16px; text-transform: uppercase; letter-spacing: 0.06em; color: var(--accent); }}
  .meta {{ color: var(--muted); font-size: 13px; }}
  .badges {{ display: flex; gap: 10px; }}
  .pill {{ display: inline-block; padding: 4px 10px; border-radius: 999px; font-size: 12px; font-weight: 700; }}
  .pass {{ background: rgba(16,185,129,.18); color: #34d399; border: 1px solid rgba(16,185,129,.4); }}
  .warn {{ background: rgba(245,158,11,.18); color: #fbbf24; border: 1px solid rgba(245,158,11,.4); }}
  .fail {{ background: rgba(239,68,68,.18); color: #f87171; border: 1px solid rgba(239,68,68,.4); }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 12px; }}
  .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 14px 16px; }}
  .k {{ font-size: 12px; color: var(--muted); }}
  .v {{ font-size: 22px; font-weight: 700; margin-top: 4px; color: #f9fafb; }}
  .sub {{ font-size: 12px; color: var(--muted); margin-top: 2px; }}
  table {{ width: 100%; border-collapse: collapse; background: var(--card); border: 1px solid var(--border); border-radius: 10px; overflow: hidden; font-size: 13px; }}
  th, td {{ padding: 10px 12px; border-bottom: 1px solid var(--border); text-align: left; vertical-align: top; }}
  th {{ background: #0f172a; color: var(--muted); font-weight: 600; font-size: 12px; text-transform: uppercase; }}
  td.num, th.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  .neg {{ color: #f87171; font-weight: 600; }}
  .muted {{ color: var(--muted); }}
  ul {{ margin: 8px 0 0 18px; padding: 0; }}
  li {{ margin-bottom: 6px; }}
  .footer {{ margin-top: 32px; padding-top: 16px; border-top: 1px solid var(--border); font-size: 12px; color: var(--muted); }}
  .print-btn {{ cursor: pointer; background: #0f172a; color: #e2e8f0; border: 1px solid #334155; border-radius: 8px; padding: 6px 12px; font-size: 12px; font-weight: 600; }}
  @page {{ size: A4; margin: 14mm; }}
  @media print {{
    body {{ background: #ffffff !important; color: #0f172a !important; padding: 0 !important; }}
    .no-print {{ display: none !important; }}
    .card, table {{ background: #f8fafc !important; border-color: #cbd5e1 !important; break-inside: avoid; }}
    th {{ background: #e2e8f0 !important; color: #334155 !important; }}
    td, th {{ border-bottom-color: #cbd5e1 !important; }}
    h1, .v {{ color: #0f172a !important; }}
    h2 {{ color: #0369a1 !important; }}
    .meta, .k, .sub, .footer, .muted {{ color: #475569 !important; }}
  }}
</style>
</head>
<body>
<div class="wrap">
  <div class="hdr">
    <div>
      <h1>VN EM Risk Pulse — {_esc(p.name)}</h1>
      <div class="meta">Source: {_esc(report.data_source)} &middot; Window: {_esc(report.period_start)} to {_esc(report.period_end)} ({report.observations} days) &middot; AUM: {_esc(_fmt_bn(p.aum_vnd))} &middot; Benchmark: {_esc(p.benchmark)}</div>
    </div>
    <div class="badges">
      <span class="pill {_esc(verdict_cls)}">GATE: {_esc(val.gate_verdict)}</span>
      <span class="pill {'pass' if liq.liquidity_grade in {'A','B'} else 'warn' if liq.liquidity_grade == 'C' else 'fail'}">LIQUIDITY: GRADE {_esc(liq.liquidity_grade)}</span>
      <button type="button" class="print-btn no-print" onclick="window.print()">Print / Save PDF</button>
    </div>
  </div>

  <div class="grid">
    <div class="card"><div class="k">Annualized Return / Vol</div><div class="v">{r.annualized_return:.2%} / {r.annualized_vol:.2%}</div><div class="sub">Gross Sharpe: {r.sharpe_ratio:.2f} &middot; Sortino: {r.sortino_ratio:.2f}</div></div>
    <div class="card"><div class="k">Net Return / Sharpe ({val.base_tc_bps:.0f} bps)</div><div class="v">{val.net_annual_return_at_base_tc:.2%} / {val.net_sharpe_at_base_tc:.2f}</div><div class="sub">Annual drag: {_esc(f"{liq.estimated_annual_cost_drag_bps:.1f}")} bps incl. impact</div></div>
    <div class="card"><div class="k">Deflated Sharpe Ratio (DSR)</div><div class="v">{val.dsr:.3f}</div><div class="sub">{val.num_trials} trials &middot; PSR: {val.psr:.3f} &middot; MinTRL: {_esc(min_trl)}</div></div>
    <div class="card"><div class="k">Max Drawdown &amp; 95% CVaR</div><div class="v">{r.max_drawdown:.2%}</div><div class="sub">DD streak: {r.max_drawdown_duration_days}d &middot; 1d CVaR95: {r.cvar_95_hist:.2%}</div></div>
    <div class="card"><div class="k">HOSE Stress Exit / FTSE Share</div><div class="v">{liq.weighted_dtl_stress:.2f}d</div><div class="sub">FTSE Ready: {liq.ftse_investable_weight_pct:.1f}% &middot; Effective N: {r.effective_n:.2f}</div></div>
  </div>

  <h2>1. Position Microstructure &amp; FTSE EM Readiness</h2>
  <table>
    <thead><tr><th>Ticker</th><th>Sector</th><th class="num">Weight</th><th class="num">Position</th><th class="num">ADV</th><th class="num">DTL Norm</th><th class="num">DTL Stress</th><th class="num">Impact (bps)</th><th class="num">FOL Left</th><th>FTSE EM</th></tr></thead>
    <tbody>{pos_rows}</tbody>
  </table>

  <h2>2. Transaction Cost Sensitivity Matrix</h2>
  <table>
    <thead><tr><th class="num">Round-Trip TC</th><th class="num">Annual Drag</th><th class="num">Net Return</th><th class="num">Net Sharpe</th></tr></thead>
    <tbody>{tc_rows}</tbody>
  </table>

  <h2>3. Vietnam Macro &amp; HOSE Stress Scenarios</h2>
  <table>
    <thead><tr><th>Scenario</th><th class="num">Impact</th><th class="num">Estimated Loss</th><th class="num">Stressed AUM</th><th>Worst Name</th><th class="num">Exit Horizon</th></tr></thead>
    <tbody>{stress_rows}</tbody>
  </table>

  <h2>4. Risk Warnings &amp; Recommendations</h2>
  <div class="grid">
    <div class="card"><strong>Warnings</strong>{warnings_html}</div>
    <div class="card"><strong>Actionable Recommendations</strong>{recs_html}</div>
  </div>

  <div class="footer">Generated at {_esc(report.generated_at)} &middot; Diagnostic analytics software for institutional quantitative risk evaluation only; does not constitute licensed investment advice or execution brokerage.</div>
</div>
</body>
</html>
"""


def _comparison_rows(comp: ComparisonReport) -> list[tuple[str, str, str, str]]:
    b, c, d = comp.baseline, comp.candidate, comp.deltas
    b_crunch = next((s for s in b.stress_tests if s.scenario_id == "2022_bond_margin_crunch"), None)
    c_crunch = next((s for s in c.stress_tests if s.scenario_id == "2022_bond_margin_crunch"), None)
    b_loss = b_crunch.estimated_loss_vnd if b_crunch else 0.0
    c_loss = c_crunch.estimated_loss_vnd if c_crunch else 0.0
    return [
        (
            "FTSE EM Investable Weight",
            f"{b.liquidity.ftse_investable_weight_pct:.1f}%",
            f"{c.liquidity.ftse_investable_weight_pct:.1f}%",
            f"{d.delta_ftse_investable_weight_pct:+.1f}%",
        ),
        (
            "Liquidity Grade / Stress DTL",
            f"Grade {b.liquidity.liquidity_grade} ({b.liquidity.weighted_dtl_stress:.2f}d)",
            f"Grade {c.liquidity.liquidity_grade} ({c.liquidity.weighted_dtl_stress:.2f}d)",
            f"{d.delta_weighted_dtl_stress_days:+.2f}d",
        ),
        (
            "Net Annual Return / Sharpe",
            f"{b.validation.net_annual_return_at_base_tc:.2%} ({b.validation.net_sharpe_at_base_tc:.2f})",
            f"{c.validation.net_annual_return_at_base_tc:.2%} ({c.validation.net_sharpe_at_base_tc:.2f})",
            f"{d.delta_net_sharpe:+.2f} SR",
        ),
        (
            "Annualized Vol / Max Drawdown",
            f"{b.risk.annualized_vol:.2%} / {b.risk.max_drawdown:.2%}",
            f"{c.risk.annualized_vol:.2%} / {c.risk.max_drawdown:.2%}",
            f"{d.delta_max_drawdown:+.2%} DD",
        ),
        (
            "Est. Annual Cost Drag (incl. Impact)",
            f"{b.liquidity.estimated_annual_cost_drag_bps:.1f} bps",
            f"{c.liquidity.estimated_annual_cost_drag_bps:.1f} bps",
            f"{d.delta_annual_cost_drag_bps:+.1f} bps",
        ),
        (
            "2022 Bond & Margin Crunch Loss",
            _fmt_bn(b_loss),
            _fmt_bn(c_loss),
            f"{d.delta_bond_crunch_loss_vnd / 1e9:+.2f}B VND",
        ),
        (
            "Effective N / Holdings Count",
            f"{b.risk.effective_n:.2f} ({len(b.portfolio.holdings)} stocks)",
            f"{c.risk.effective_n:.2f} ({len(c.portfolio.holdings)} stocks)",
            f"{d.delta_effective_n:+.2f}",
        ),
        (
            "Deflated Sharpe Ratio (DSR)",
            f"{b.validation.dsr:.3f} ({b.validation.num_trials} trials)",
            f"{c.validation.dsr:.3f} ({c.validation.num_trials} trials)",
            f"{d.delta_dsr:+.3f}",
        ),
    ]


def render_comparison_markdown(comp: ComparisonReport) -> str:
    """Render Before-vs-After portfolio audit comparison in Markdown."""
    rows = _comparison_rows(comp)
    lines = [
        f"# VN EM Risk Pulse — Before vs. After Comparison",
        "",
        f"- **Baseline:** `{comp.baseline.portfolio.name}` ({_fmt_bn(comp.baseline.portfolio.aum_vnd)})",
        f"- **Candidate:** `{comp.candidate.portfolio.name}` ({_fmt_bn(comp.candidate.portfolio.aum_vnd)})",
        f"- **Generated:** `{comp.generated_at}`",
        "",
        "## 1. Before vs. After Executive Delta",
        "",
        "| Metric | Baseline | Candidate | Delta |",
        "| --- | ---: | ---: | ---: |",
    ]
    for metric, base_v, cand_v, delta_v in rows:
        lines.append(f"| {metric} | {base_v} | {cand_v} | {delta_v} |")

    lines.extend(["", "## 2. Candidate Holdings Allocation", "", "| Ticker | Sector | Weight | FTSE Ready |", "| --- | --- | ---: | :---: |"])
    for pos in comp.candidate.liquidity.positions:
        lines.append(f"| {pos.ticker} | {pos.sector} | {pos.weight:.2%} | {'YES' if pos.ftse_em_ready else 'NO'} |")

    lines.extend(["", "## 3. Quantified Summary Highlights"])
    for h in comp.summary_highlights:
        lines.append(f"- {h}")

    lines.extend(["", "---", "*Disclaimer: Quantitative software diagnostics only; not licensed investment advice.*"])
    return "\n".join(lines) + "\n"


def render_comparison_html(comp: ComparisonReport) -> str:
    """Render an XSS-safe standalone HTML5 Before-vs-After comparison report."""
    b_name = _esc(comp.baseline.portfolio.name)
    c_name = _esc(comp.candidate.portfolio.name)
    rows_html = "\n".join(
        f"<tr><td><strong>{_esc(m)}</strong></td><td class='num'>{_esc(bv)}</td>"
        f"<td class='num'>{_esc(cv)}</td><td class='num'>{_esc(dv)}</td></tr>"
        for m, bv, cv, dv in _comparison_rows(comp)
    )
    alloc_html = "\n".join(
        f"<tr><td><strong>{_esc(p.ticker)}</strong></td><td>{_esc(p.sector)}</td>"
        f"<td class='num'>{p.weight:.2%}</td><td class='num'>{_esc(_fmt_bn(p.adv_vnd))}</td>"
        f"<td>{'READY' if p.ftse_em_ready else 'BLOCKED'}</td></tr>"
        for p in comp.candidate.liquidity.positions
    )
    hl_html = "<ul>" + "".join(f"<li>{_esc(h)}</li>" for h in comp.summary_highlights) + "</ul>"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>VN EM Risk Pulse Comparison — {b_name}</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: #0b1120; color: #e5e7eb; margin: 0; padding: 32px; line-height: 1.5; }}
  .wrap {{ max-width: 1080px; margin: 0 auto; }}
  h1 {{ margin: 0 0 8px 0; font-size: 22px; color: #f9fafb; }}
  h2 {{ margin: 26px 0 10px 0; font-size: 15px; text-transform: uppercase; letter-spacing: 0.06em; color: #38bdf8; }}
  .meta {{ color: #9ca3af; font-size: 13px; margin-bottom: 20px; }}
  table {{ width: 100%; border-collapse: collapse; background: #111827; border: 1px solid #1f2937; border-radius: 10px; overflow: hidden; font-size: 13px; }}
  th, td {{ padding: 10px 12px; border-bottom: 1px solid #1f2937; text-align: left; }}
  th {{ background: #0f172a; color: #9ca3af; font-size: 12px; text-transform: uppercase; }}
  td.num, th.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  .box {{ background: #111827; border: 1px solid #1f2937; border-radius: 10px; padding: 14px 18px; }}
  .footer {{ margin-top: 28px; padding-top: 14px; border-top: 1px solid #1f2937; font-size: 12px; color: #9ca3af; }}
  .print-btn {{ cursor: pointer; background: #0f172a; color: #e2e8f0; border: 1px solid #334155; border-radius: 8px; padding: 6px 12px; font-size: 12px; font-weight: 600; }}
  @page {{ size: A4; margin: 14mm; }}
  @media print {{
    body {{ background: #ffffff !important; color: #0f172a !important; padding: 0 !important; }}
    .no-print {{ display: none !important; }}
    .box, table {{ background: #f8fafc !important; border-color: #cbd5e1 !important; break-inside: avoid; }}
    th {{ background: #e2e8f0 !important; color: #334155 !important; }}
    td, th {{ border-bottom-color: #cbd5e1 !important; }}
    h1 {{ color: #0f172a !important; }}
    h2 {{ color: #0369a1 !important; }}
    .meta, .footer {{ color: #475569 !important; }}
  }}
</style>
</head>
<body>
<div class="wrap">
  <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap;">
    <div>
      <h1>Before vs. After FTSE Risk Comparison</h1>
      <div class="meta">Baseline: <strong>{b_name}</strong> &rarr; Candidate: <strong>{c_name}</strong> &middot; Generated {_esc(comp.generated_at)}</div>
    </div>
    <button type="button" class="print-btn no-print" onclick="window.print()">Print / Save PDF</button>
  </div>
  <h2>1. Executive Quantitative Deltas</h2>
  <table>
    <thead><tr><th>Metric</th><th class="num">Baseline</th><th class="num">Candidate</th><th class="num">Delta</th></tr></thead>
    <tbody>{rows_html}</tbody>
  </table>
  <h2>2. Candidate Portfolio Allocation</h2>
  <table>
    <thead><tr><th>Ticker</th><th>Sector</th><th class="num">Weight</th><th class="num">ADV</th><th>FTSE EM</th></tr></thead>
    <tbody>{alloc_html}</tbody>
  </table>
  <h2>3. Key Diagnostic Improvements</h2>
  <div class="box">{hl_html}</div>
  <div class="footer">Diagnostic analytics software for institutional quantitative risk evaluation only; not licensed investment advice.</div>
</div>
</body>
</html>
"""
