"""Static GitHub Pages executive showcase builder for VN EM Risk Pulse."""

from __future__ import annotations

import html
import json
import shutil
from pathlib import Path

from vn_em_risk_pulse.auditor import run_portfolio_audit
from vn_em_risk_pulse.comparator import compare_portfolios, suggest_ftse_rebalance
from vn_em_risk_pulse.data_provider import sample_vn30_portfolio
from vn_em_risk_pulse.models import Holding, PortfolioInput
from vn_em_risk_pulse.reporter import (
    render_comparison_html,
    render_comparison_markdown,
    render_html_report,
    render_markdown_report,
)


def _retail_benchmark_portfolio() -> PortfolioInput:
    return PortfolioInput(
        name="Retail Concentrated Speculative Portfolio",
        aum_vnd=50_000_000_000.0,
        holdings=[
            Holding(ticker="VHM", weight=0.35),
            Holding(ticker="VND", weight=0.25),
            Holding(ticker="TCB", weight=0.20),
            Holding(ticker="GAS", weight=0.20),
        ],
        benchmark="VNINDEX",
        num_trials=250,
        tc_bps_round_trip=50.0,
        adv_participation_cap=0.10,
        annualized_turnover=6.0,
        data_source="offline",
    )


def _write_audit_prefix(demo_dir: Path, prefix: str, report_obj: object, md: str, html_str: str) -> None:
    payload = json.dumps(report_obj.model_dump(mode="json"), indent=2, allow_nan=False)  # type: ignore[attr-defined]
    (demo_dir / f"{prefix}.json").write_text(payload + "\n", encoding="utf-8")
    (demo_dir / f"{prefix}.md").write_text(md, encoding="utf-8")
    (demo_dir / f"{prefix}.html").write_text(html_str, encoding="utf-8")


def build_showcase_site(out_dir: Path) -> None:
    """Generate deterministic static HTML/JSON executive demos and GitHub Pages portal."""
    out_dir.mkdir(parents=True, exist_ok=True)
    demo_dir = out_dir / "demo"
    demo_dir.mkdir(parents=True, exist_ok=True)

    core_port = sample_vn30_portfolio()
    retail_port = _retail_benchmark_portfolio()
    rebal_port = suggest_ftse_rebalance(retail_port)

    core_rep = run_portfolio_audit(core_port)
    retail_rep = run_portfolio_audit(retail_port)
    comp_rep = compare_portfolios(retail_port, rebal_port)

    _write_audit_prefix(
        demo_dir,
        "core-audit",
        core_rep,
        render_markdown_report(core_rep),
        render_html_report(core_rep),
    )
    _write_audit_prefix(
        demo_dir,
        "retail-audit",
        retail_rep,
        render_markdown_report(retail_rep),
        render_html_report(retail_rep),
    )
    _write_audit_prefix(
        demo_dir,
        "ftse-comparison",
        comp_rep,
        render_comparison_markdown(comp_rep),
        render_comparison_html(comp_rep),
    )

    # Copy cockpit preview image if present in repo docs/assets and building elsewhere
    repo_root = Path(__file__).resolve().parents[2]
    src_preview = repo_root / "docs" / "assets" / "dashboard-preview.png"
    dst_preview = out_dir / "assets" / "dashboard-preview.png"
    if src_preview.is_file() and src_preview.resolve() != dst_preview.resolve():
        dst_preview.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_preview, dst_preview)

    esc = html.escape
    d = comp_rep.deltas
    index_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>VN EM Risk Pulse — Post-FTSE Quantitative Audit Showcase</title>
<style>
  :root {{
    --bg: #070b14; --panel: #0f172a; --panel2: #111827; --border: #1e293b;
    --text: #e2e8f0; --muted: #94a3b8; --accent: #38bdf8; --good: #10b981; --warn: #f59e0b;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: var(--bg); color: var(--text); line-height: 1.5; }}
  .wrap {{ max-width: 1280px; margin: 0 auto; padding: 28px 24px 48px; }}
  .hero {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 20px; flex-wrap: wrap; border-bottom: 1px solid var(--border); padding-bottom: 20px; margin-bottom: 20px; }}
  h1 {{ margin: 0 0 6px; font-size: 26px; letter-spacing: -0.02em; color: #f8fafc; }}
  .sub {{ color: var(--muted); font-size: 14px; max-width: 760px; }}
  .actions {{ display: flex; gap: 8px; flex-wrap: wrap; }}
  a.btn, button.tab {{ text-decoration: none; cursor: pointer; background: var(--panel); color: var(--text); border: 1px solid var(--border); border-radius: 8px; padding: 8px 13px; font-size: 12px; font-weight: 600; transition: .15s; }}
  a.btn:hover, button.tab:hover {{ border-color: var(--accent); }}
  a.btn.primary, button.tab.active {{ background: linear-gradient(135deg, #0284c7, #4f46e5); border-color: transparent; color: #fff; }}
  .kpis {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; margin-bottom: 20px; }}
  @media (max-width: 960px) {{ .kpis {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
  .kpi {{ background: var(--panel); border: 1px solid var(--border); border-radius: 10px; padding: 14px 16px; }}
  .kpi .k {{ font-size: 11px; color: var(--muted); text-transform: uppercase; letter-spacing: .05em; }}
  .kpi .v {{ font-size: 20px; font-weight: 700; margin-top: 4px; font-variant-numeric: tabular-nums; }}
  .kpi .s {{ font-size: 12px; color: var(--muted); margin-top: 2px; }}
  .tabs {{ display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; margin-bottom: 12px; }}
  .tab-group {{ display: flex; gap: 8px; flex-wrap: wrap; }}
  .viewer {{ background: var(--panel2); border: 1px solid var(--border); border-radius: 12px; overflow: hidden; }}
  iframe {{ width: 100%; height: 780px; border: 0; background: #0b1120; display: block; }}
  .arch-pane {{ padding: 24px; display: none; }}
  .arch-pane img {{ width: 100%; max-width: 1160px; border: 1px solid var(--border); border-radius: 10px; display: block; margin-bottom: 20px; }}
  .cli-box {{ background: #090e1a; border: 1px solid var(--border); border-radius: 8px; padding: 14px 16px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; overflow-x: auto; color: #bae6fd; }}
  .footer {{ margin-top: 22px; font-size: 12px; color: var(--muted); border-top: 1px solid var(--border); padding-top: 14px; }}
</style>
</head>
<body>
<div class="wrap">
  <div class="hero">
    <div>
      <h1>VN EM Risk Pulse — Executive Demo Showcase</h1>
      <div class="sub">
        Deterministic post-FTSE Vietnam Emerging-Market tail-risk, HOSE &plusmn;7% liquidity stress &amp; Deflated Sharpe validation reports. Zero runtime backend required below &mdash; generated directly from the verified Python 3.13 CLI.
      </div>
    </div>
    <div class="actions">
      <a class="btn primary" href="https://github.com/danefromabove/vn-em-risk-pulse" target="_blank" rel="noopener">GitHub Repository</a>
      <a class="btn" href="demo/ftse-comparison.html" target="_blank" rel="noopener">Full Comparison Report</a>
      <a class="btn" href="demo/core-audit.json" download>Core JSON</a>
      <a class="btn" href="demo/ftse-comparison.json" download>Comparison JSON</a>
    </div>
  </div>

  <div class="kpis">
    <div class="kpi">
      <div class="k">VN30 Core (10B VND)</div>
      <div class="v">{core_rep.risk.annualized_return:.2%} Gross / Grade {esc(core_rep.liquidity.liquidity_grade)}</div>
      <div class="s">Net SR: {core_rep.validation.net_sharpe_at_base_tc:.2f} &middot; FTSE: {core_rep.liquidity.ftse_investable_weight_pct:.0f}% &middot; DSR: {core_rep.validation.dsr:.3f}</div>
    </div>
    <div class="kpi">
      <div class="k">Retail Speculative (50B VND)</div>
      <div class="v">{retail_rep.risk.annualized_return:.2%} Gross / Grade {esc(retail_rep.liquidity.liquidity_grade)}</div>
      <div class="s">Drag: {retail_rep.liquidity.estimated_annual_cost_drag_bps:.1f} bps &middot; FTSE: {retail_rep.liquidity.ftse_investable_weight_pct:.0f}% &middot; DSR: {retail_rep.validation.dsr:.3f}</div>
    </div>
    <div class="kpi">
      <div class="k">Auto FTSE Rebalance Delta</div>
      <div class="v">{d.delta_ftse_investable_weight_pct:+.1f}% FTSE / {d.delta_net_sharpe:+.2f} SR</div>
      <div class="s">Cost drag: {d.delta_annual_cost_drag_bps:+.1f} bps &middot; Eff N: {d.delta_effective_n:+.2f}</div>
    </div>
    <div class="kpi">
      <div class="k">2022 Bond Crunch Reduction</div>
      <div class="v">{d.delta_bond_crunch_loss_vnd / 1e9:+.2f}B VND Loss</div>
      <div class="s">Decree 363/2026/ND-CP &amp; PDPL BYOD-ready architecture</div>
    </div>
  </div>

  <div class="tabs">
    <div class="tab-group">
      <button class="tab active" type="button" data-src="demo/ftse-comparison.html">Before vs. After FTSE Rebalance</button>
      <button class="tab" type="button" data-src="demo/core-audit.html">VN30 Post-FTSE Core Audit</button>
      <button class="tab" type="button" data-src="demo/retail-audit.html">Retail Stress Audit</button>
      <button class="tab" type="button" data-mode="arch">Interactive Cockpit &amp; CLI Quickstart</button>
    </div>
    <a id="open-tab" class="btn" href="demo/ftse-comparison.html" target="_blank" rel="noopener">Open Active Report Fullscreen</a>
  </div>

  <div class="viewer">
    <iframe id="report-frame" src="demo/ftse-comparison.html" title="VN EM Risk Pulse Report Preview"></iframe>
    <div id="arch-pane" class="arch-pane">
      <img src="assets/dashboard-preview.png" alt="VN EM Risk Pulse Interactive Web Cockpit" />
      <div class="cli-box">
# Decree 363/2026/ND-CP local broker CSV audit &amp; automatic FTSE comparison
vn-risk-pulse import-csv --csv examples/client_holdings_sample.csv --source csv --prices-dir /path/to/ohlcv --out-dir out/live-audit
vn-risk-pulse compare --baseline examples/retail_concentrated_portfolio.json --auto-ftse --out-dir out/comparison
vn-risk-pulse serve --host 127.0.0.1 --port 8000
      </div>
    </div>
  </div>

  <div class="footer">
    Built by <strong>danefromabove</strong> &middot; MIT Licensed Open-Core Software &middot; Diagnostic quantitative risk tooling only; does not constitute licensed securities investment advice.
  </div>
</div>
<script>
(() => {{
  const tabs = document.querySelectorAll(".tab");
  const frame = document.getElementById("report-frame");
  const arch = document.getElementById("arch-pane");
  const openBtn = document.getElementById("open-tab");

  tabs.forEach((btn) => {{
    btn.addEventListener("click", () => {{
      tabs.forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      if (btn.dataset.mode === "arch") {{
        frame.style.display = "none";
        arch.style.display = "block";
        openBtn.style.display = "none";
      }} else {{
        arch.style.display = "none";
        frame.style.display = "block";
        frame.src = btn.dataset.src;
        openBtn.href = btn.dataset.src;
        openBtn.style.display = "inline-block";
      }}
    }});
  }});
}})();
</script>
</body>
</html>
"""
    (out_dir / "index.html").write_text(index_html, encoding="utf-8")
