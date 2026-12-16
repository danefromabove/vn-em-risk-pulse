"""Static GitHub Pages self-serve risk checker & executive showcase builder."""

from __future__ import annotations

import html
import json
import shutil
from pathlib import Path

from vn_em_risk_pulse.auditor import run_portfolio_audit
from vn_em_risk_pulse.comparator import compare_portfolios, suggest_ftse_rebalance
from vn_em_risk_pulse.data_provider import OfflineVNDataProvider, VN30_UNIVERSE, sample_vn30_portfolio
from vn_em_risk_pulse.models import Holding, PortfolioInput
from vn_em_risk_pulse.reporter import (
    render_comparison_html,
    render_comparison_markdown,
    render_html_report,
    render_markdown_report,
)
from vn_em_risk_pulse.site_config import load_site_config
from vn_em_risk_pulse.weekly_pulse import generate_weekly_pulse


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


def _export_universe_engine_data(demo_dir: Path) -> None:
    tickers = sorted(VN30_UNIVERSE)
    ds = OfflineVNDataProvider().load(tickers, n_days=756, seed=20260921)
    bench_rets = ds.benchmark_prices.pct_change().dropna()
    asset_rets = ds.prices.pct_change().dropna()

    payload = {
        "dates": [str(d.date()) for d in asset_rets.index],
        "benchmark_returns": [round(float(x), 6) for x in bench_rets.to_numpy()],
        "asset_returns": {
            sym: [round(float(x), 6) for x in asset_rets[sym].to_numpy()]
            for sym in tickers
        },
        "universe": {sym: VN30_UNIVERSE[sym].model_dump(mode="json") for sym in tickers},
    }
    (demo_dir / "universe-engine-data.json").write_text(
        json.dumps(payload, separators=(",", ":"), allow_nan=False) + "\n",
        encoding="utf-8",
    )


def build_showcase_site(out_dir: Path) -> None:
    """Generate zero-server Self-Serve CSV checker, weekly pulse & static GitHub Pages showcase."""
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
    _export_universe_engine_data(demo_dir)
    generate_weekly_pulse(out_dir)

    repo_root = Path(__file__).resolve().parents[2]
    src_preview = repo_root / "docs" / "assets" / "dashboard-preview.png"
    dst_preview = out_dir / "assets" / "dashboard-preview.png"
    if src_preview.is_file() and src_preview.resolve() != dst_preview.resolve():
        dst_preview.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_preview, dst_preview)

    cfg = load_site_config()
    esc = html.escape
    d = comp_rep.deltas
    audit_cta = esc(cfg.audit_request_url, quote=True)
    hiring_cta = esc(cfg.hiring_contact_url, quote=True)
    repo_url = esc(cfg.repo_url, quote=True)

    index_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>VN EM Risk Pulse — Self-Serve Risk Checker &amp; Showcase</title>
<style>
  :root {{
    --bg: #070b14; --panel: #0f172a; --panel2: #111827; --border: #1e293b;
    --text: #e2e8f0; --muted: #94a3b8; --accent: #38bdf8; --pass: #10b981; --warn: #f59e0b; --fail: #ef4444;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: var(--bg); color: var(--text); line-height: 1.5; }}
  .wrap {{ max-width: 1320px; margin: 0 auto; padding: 24px 22px 48px; }}
  .hero {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 18px; flex-wrap: wrap; border-bottom: 1px solid var(--border); padding-bottom: 18px; margin-bottom: 18px; }}
  h1 {{ margin: 0 0 6px; font-size: 25px; letter-spacing: -0.02em; color: #f8fafc; }}
  .sub {{ color: var(--muted); font-size: 13px; max-width: 740px; }}
  .actions {{ display: flex; gap: 8px; flex-wrap: wrap; }}
  a.btn, button.tab, button.act {{ text-decoration: none; cursor: pointer; background: var(--panel); color: var(--text); border: 1px solid var(--border); border-radius: 8px; padding: 8px 12px; font-size: 12px; font-weight: 600; transition: .15s; }}
  a.btn:hover, button.tab:hover, button.act:hover {{ border-color: var(--accent); }}
  a.btn.primary, button.tab.active, button.act.primary {{ background: linear-gradient(135deg, #0284c7, #4f46e5); border-color: transparent; color: #fff; }}
  .tabs {{ display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; margin-bottom: 16px; }}
  .tab-group {{ display: flex; gap: 8px; flex-wrap: wrap; }}
  .grid-main {{ display: grid; grid-template-columns: 350px minmax(0, 1fr); gap: 18px; }}
  .grid-main > aside, .grid-main > section {{ min-width: 0; }}
  @media (max-width: 1024px) {{ .grid-main {{ grid-template-columns: minmax(0, 1fr); }} }}
  .card {{ background: var(--panel); border: 1px solid var(--border); border-radius: 12px; padding: 15px; margin-bottom: 14px; }}
  .card h2 {{ margin: 0 0 10px; font-size: 12px; text-transform: uppercase; letter-spacing: .06em; color: var(--accent); }}
  label {{ display: block; font-size: 11px; color: var(--muted); margin-bottom: 4px; }}
  input, select {{ width: 100%; background: #090e1a; color: var(--text); border: 1px solid var(--border); border-radius: 8px; padding: 7px 9px; font-size: 13px; }}
  .row2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 10px; }}
  .kpis5 {{ display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 10px; margin-bottom: 14px; }}
  @media (max-width: 1180px) {{ .kpis5 {{ grid-template-columns: repeat(auto-fit, minmax(165px, 1fr)); }} }}
  .kpi {{ background: var(--panel); border: 1px solid var(--border); border-radius: 10px; padding: 12px 13px; }}
  .kpi .k {{ font-size: 11px; color: var(--muted); text-transform: uppercase; }}
  .kpi .v {{ font-size: 18px; font-weight: 700; margin-top: 3px; font-variant-numeric: tabular-nums; color: #f8fafc; }}
  .kpi .s {{ font-size: 11px; color: var(--muted); margin-top: 2px; }}
  .pill {{ display: inline-flex; padding: 3px 9px; border-radius: 999px; font-size: 11px; font-weight: 700; border: 1px solid transparent; }}
  .pill.pass {{ background: rgba(16,185,129,.16); color: #34d399; border-color: rgba(16,185,129,.4); }}
  .pill.warn {{ background: rgba(245,158,11,.16); color: #fbbf24; border-color: rgba(245,158,11,.4); }}
  .pill.fail {{ background: rgba(239,68,68,.16); color: #f87171; border-color: rgba(239,68,68,.4); }}
  .dropzone {{ border: 1.5px dashed #334155; border-radius: 10px; padding: 12px; text-align: center; font-size: 12px; color: var(--muted); cursor: pointer; margin-bottom: 10px; background: #090e1a; }}
  .dropzone.drag {{ border-color: var(--accent); color: #f8fafc; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
  th, td {{ padding: 8px 9px; border-bottom: 1px solid var(--border); text-align: left; }}
  th {{ color: var(--muted); font-size: 11px; text-transform: uppercase; background: #0b1220; }}
  td.num, th.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  .pos {{ color: #34d399; font-weight: 600; }}
  .neg {{ color: #f87171; font-weight: 600; }}
  .err {{ background: rgba(239,68,68,.15); border: 1px solid rgba(239,68,68,.4); color: #fca5a5; padding: 9px 12px; border-radius: 8px; font-size: 12px; margin-bottom: 12px; display: none; }}
  .cta-bar {{ display: flex; justify-content: space-between; align-items: center; gap: 14px; flex-wrap: wrap; background: linear-gradient(135deg, rgba(2,132,199,.12), rgba(79,70,229,.12)); border: 1px solid #1e3a8a; border-radius: 12px; padding: 16px 18px; margin-top: 14px; }}
  iframe {{ width: 100%; height: 760px; border: 0; background: #0b1120; display: block; border-radius: 10px; }}
  .pane {{ display: none; }}
  .pane.active {{ display: block; }}
  svg {{ width: 100%; height: auto; display: block; }}
  .footer {{ margin-top: 20px; font-size: 12px; color: var(--muted); border-top: 1px solid var(--border); padding-top: 12px; }}
  @page {{ size: A4; margin: 12mm; }}
  @media print {{
    body {{ background: #ffffff !important; color: #0f172a !important; }}
    .no-print, aside {{ display: none !important; }}
    .grid-main {{ display: block !important; }}
    .card, .kpi {{ background: #f8fafc !important; border-color: #cbd5e1 !important; break-inside: avoid; }}
    th {{ background: #e2e8f0 !important; color: #334155 !important; }}
    h1, h2, .kpi .v {{ color: #0f172a !important; }}
    .sub, .kpi .k, .kpi .s, .footer {{ color: #475569 !important; }}
  }}
</style>
</head>
<body>
<div class="wrap">
  <div class="hero">
    <div>
      <h1>VN EM Risk Pulse — Self-Serve Quantitative Risk Engine</h1>
      <div class="sub">
        Zero-server browser portfolio diagnostic for Vietnam equities (post-FTSE Secondary EM). Drop any CSV, compare Before-vs-After FTSE rebalance, print PDF, or inspect weekly automated runs — 100% private in-browser compute.
      </div>
    </div>
    <div class="actions no-print">
      <a class="btn primary" href="{audit_cta}" target="_blank" rel="noopener">Request Tier-1 Audit</a>
      <a class="btn" href="{hiring_cta}" target="_blank" rel="noopener">Discuss Quant/Risk Role</a>
      <a class="btn" href="{repo_url}" target="_blank" rel="noopener">GitHub Repo</a>
    </div>
  </div>

  <div class="tabs no-print">
    <div class="tab-group">
      <button class="tab active" type="button" data-pane="pane-self">Self-Serve CSV Risk Checker</button>
      <button class="tab" type="button" data-pane="pane-compare" data-iframe="demo/ftse-comparison.html">Before vs. After FTSE ({d.delta_ftse_investable_weight_pct:+.0f}% FTSE)</button>
      <button class="tab" type="button" data-pane="pane-core" data-iframe="demo/core-audit.html">VN30 Core Audit ({core_rep.risk.annualized_return:.1%})</button>
      <button class="tab" type="button" data-pane="pane-weekly" data-iframe="demo/weekly-pulse.html">Weekly Risk Pulse</button>
      <button class="tab" type="button" data-pane="pane-arch">CLI &amp; Architecture</button>
    </div>
    <button id="btn-print-page" class="act no-print" type="button" onclick="window.print()">Print / Save PDF (A4)</button>
  </div>

  <!-- TAB 1: SELF-SERVE IN-BROWSER CHECKER -->
  <div id="pane-self" class="pane active">
    <div class="grid-main">
      <aside>
        <div class="card">
          <h2>1. Upload CSV or Pick Preset</h2>
          <div id="csv-dropzone" class="dropzone" tabindex="0">
            Drop client <strong>.csv</strong> here (<code>ticker,value_vnd</code> or <code>weight</code>) or click to browse
            <input id="csv-file-input" type="file" accept=".csv,text/csv" style="display:none;" />
          </div>
          <div style="display:flex;gap:8px;margin-bottom:10px;">
            <button id="btn-download-sample-csv" class="act" type="button" style="flex:1;">Download Sample CSV</button>
          </div>
          <div style="margin-bottom:10px;">
            <label for="self-preset">Quick Preset Mandate</label>
            <select id="self-preset">
              <option value="retail">Retail Concentrated (50B · High Cost / Non-FTSE)</option>
              <option value="core">VN30 Post-FTSE Core (10B · Grade A)</option>
              <option value="inst">FTSE EM 500B Block Mandate (Grade C Scale)</option>
            </select>
          </div>
          <div class="row2">
            <div><label for="self-aum">AUM (Billion VND)</label><input id="self-aum" type="number" step="1" min="0.1" value="50" /></div>
            <div><label for="self-trials">Backtest Trials (N)</label><input id="self-trials" type="number" step="1" min="1" value="250" /></div>
          </div>
          <div class="row2">
            <div><label for="self-tc">Round-Trip TC (bps)</label><input id="self-tc" type="number" step="5" min="0" value="50" /></div>
            <div><label for="self-turn">Annual Turnover (x)</label><input id="self-turn" type="number" step="0.25" min="0" value="6" /></div>
          </div>
        </div>

        <div class="card">
          <h2>2. Portfolio Holdings</h2>
          <div class="row2" style="grid-template-columns:1fr auto;margin-bottom:8px;">
            <select id="self-add-sym"></select>
            <button id="btn-add-sym" class="act" type="button">+ Add</button>
          </div>
          <table id="self-holdings-tbl">
            <thead><tr><th>Ticker</th><th class="num">Weight %</th><th></th></tr></thead>
            <tbody></tbody>
          </table>
          <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:10px;">
            <button id="btn-run-self" class="act primary" type="button" style="flex:1;">Run Risk Check</button>
            <button id="btn-compare-self" class="act" type="button" style="flex:1;">Auto FTSE Compare</button>
          </div>
        </div>
      </aside>

      <section>
        <div id="self-err" class="err"></div>
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;flex-wrap:wrap;gap:8px;">
          <strong id="self-title" style="font-size:15px;">Retail Concentrated Speculative Portfolio</strong>
          <div style="display:flex;gap:8px;">
            <span class="pill" id="self-badge-gate">GATE: --</span>
            <span class="pill" id="self-badge-liq">LIQUIDITY: --</span>
            <span class="pill" id="self-badge-ftse">FTSE: --</span>
          </div>
        </div>

        <div class="kpis5" id="self-kpis"></div>

        <div class="card" id="self-compare-card" style="display:none;">
          <h2>Before vs. After FTSE EM Rebalance (Client-Side Delta)</h2>
          <table>
            <thead><tr><th>Metric</th><th class="num">Baseline</th><th class="num">FTSE Rebalanced</th><th class="num">Delta</th></tr></thead>
            <tbody id="self-compare-tbody"></tbody>
          </table>
        </div>

        <div class="card">
          <h2>Cumulative Return vs. VNINDEX &amp; Drawdown Path (756d Regime)</h2>
          <div id="self-chart"></div>
        </div>

        <div class="row2">
          <div class="card">
            <h2>Position HOSE Liquidity &amp; FTSE Readiness</h2>
            <table>
              <thead><tr><th>Ticker</th><th class="num">Wt</th><th class="num">DTL Stress</th><th class="num">FOL</th><th>FTSE</th></tr></thead>
              <tbody id="self-pos-tbody"></tbody>
            </table>
          </div>
          <div class="card">
            <h2>Vietnam Stress Scenarios</h2>
            <table>
              <thead><tr><th>Scenario</th><th class="num">Impact</th><th class="num">Loss (B VND)</th></tr></thead>
              <tbody id="self-stress-tbody"></tbody>
            </table>
          </div>
        </div>

        <div class="cta-bar no-print">
          <div>
            <strong>Need this on real client/broker holdings (`--source csv --prices-dir`)?</strong>
            <div style="font-size:12px;color:var(--muted);">Get a complete 5-day Tier-1 diagnostic pack (`01-risk-audit.html` + `02-before-after-ftse.html` + non-advisory SOW) or discuss a Quant/Risk Engineer role.</div>
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <a class="btn primary" href="{audit_cta}" target="_blank" rel="noopener">Book 5-Day Tier-1 Audit</a>
            <a class="btn" href="{hiring_cta}" target="_blank" rel="noopener">Contact for Quant Role</a>
          </div>
        </div>
      </section>
    </div>
  </div>

  <!-- PREBUILT REPORT PANES -->
  <div id="pane-compare" class="pane"><div class="card"><iframe data-src="demo/ftse-comparison.html" title="FTSE Comparison Report"></iframe></div></div>
  <div id="pane-core" class="pane"><div class="card"><iframe data-src="demo/core-audit.html" title="VN30 Core Audit"></iframe></div></div>
  <div id="pane-weekly" class="pane"><div class="card"><iframe data-src="demo/weekly-pulse.html" title="Weekly Risk Pulse"></iframe></div></div>
  <div id="pane-arch" class="pane">
    <div class="card">
      <h2>Zero-Build FastAPI Cockpit &amp; One-Command B2B Delivery</h2>
      <img src="assets/dashboard-preview.png" alt="VN EM Risk Pulse Cockpit" style="width:100%;max-width:1160px;border:1px solid var(--border);border-radius:10px;margin-bottom:14px;" />
      <pre style="background:#090e1a;border:1px solid var(--border);border-radius:8px;padding:14px;overflow-x:auto;font-size:12px;color:#bae6fd;"># 1-command Tier-1 client delivery pack (6 numbered HTML/MD/JSON/SOW files)
vn-risk-pulse deliver --client "Saigon Capital" --csv examples/client_holdings_sample.csv --out-dir out/saigon-pack

# Local Decree 363/2026/ND-CP broker OHLCV + custom HOSE/HNX metadata overrides
vn-risk-pulse import-csv --csv holdings.csv --source csv --prices-dir /path/ohlcv --metadata-file metadata.csv --out-dir out/live

# Full FastAPI server
vn-risk-pulse serve --host 127.0.0.1 --port 8000</pre>
    </div>
  </div>

  <div class="footer">
    Built by <strong>{esc(cfg.owner_display_name)}</strong> &middot; MIT Licensed Open-Core Software &middot; Purely quantitative diagnostic analytics; does not constitute licensed securities investment advice under Law on Securities 54/2019/QH14. Zero browser telemetry or investor PII stored.
  </div>
</div>

<script>
(() => {{
  const PRESETS = {{
    retail: {{
      name: "Retail Concentrated Speculative Portfolio",
      aumBn: 50, trials: 250, tcBps: 50, turnover: 6.0,
      holdings: [{{ticker:"VHM",pct:35}},{{ticker:"VND",pct:25}},{{ticker:"TCB",pct:20}},{{ticker:"GAS",pct:20}}]
    }},
    core: {{
      name: "VN30 Post-FTSE Core Portfolio",
      aumBn: 10, trials: 12, tcBps: 40, turnover: 1.5,
      holdings: [{{ticker:"FPT",pct:18}},{{ticker:"HPG",pct:16}},{{ticker:"VCB",pct:14}},{{ticker:"SSI",pct:12}},{{ticker:"MWG",pct:10}},{{ticker:"VHM",pct:10}},{{ticker:"VNM",pct:10}},{{ticker:"CTG",pct:10}}]
    }},
    inst: {{
      name: "FTSE Secondary EM 500B Block Mandate",
      aumBn: 500, trials: 8, tcBps: 30, turnover: 1.0,
      holdings: [{{ticker:"HPG",pct:22}},{{ticker:"FPT",pct:18}},{{ticker:"VCB",pct:15}},{{ticker:"VHM",pct:15}},{{ticker:"SSI",pct:12}},{{ticker:"VNM",pct:10}},{{ticker:"MWG",pct:8}}]
    }}
  }};

  const FTSE_ANCHORS = ["FPT","VCB","HPG","VNM","MWG","CTG","SSI","MSN","BID","VHM","VIC","VND"];
  const CRUNCH_SHOCKS = {{"Real Estate":-0.38,"Financials":-0.35,"Materials":-0.30,"Banking":-0.24,"Consumer Discretionary":-0.22,"Technology":-0.16,"Consumer Staples":-0.15,"Utilities":-0.14}};
  const FOREIGN_SHOCKS = {{"Financials":-0.18,"Banking":-0.15,"Materials":-0.15,"Real Estate":-0.14,"Technology":-0.13,"Consumer Staples":-0.12,"Consumer Discretionary":-0.12,"Utilities":-0.08}};
  const FX_SHOCKS = {{"Real Estate":-0.22,"Financials":-0.18,"Consumer Discretionary":-0.15,"Banking":-0.14,"Materials":-0.12,"Consumer Staples":-0.08,"Utilities":-0.06,"Technology":-0.05}};

  let ENGINE = null;
  let HOLDINGS = [];
  let PORT_NAME = PRESETS.retail.name;
  const el = (id) => document.getElementById(id);

  function showErr(msg) {{
    const b = el("self-err");
    if (!msg) {{ b.style.display = "none"; b.textContent = ""; return; }}
    b.textContent = msg; b.style.display = "block";
  }}

  // Standard normal CDF (Abramowitz & Stegun 7.1.26)
  function normCdf(x) {{
    const sign = x < 0 ? -1 : 1;
    const ax = Math.abs(x) / Math.SQRT2;
    const t = 1 / (1 + 0.3275911 * ax);
    const y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-ax * ax);
    return 0.5 * (1 + sign * y);
  }}

  // Acklam rational inverse normal CDF
  function normInv(p) {{
    if (p <= 0) return -8; if (p >= 1) return 8;
    const a = [-3.969683028665376e+01,2.209460984245205e+02,-2.759285104469687e+02,1.383577518672690e+02,-3.066479806614716e+01,2.506628277459239e+00];
    const b = [-5.447609879822406e+01,1.615858368580409e+02,-1.556989798598866e+02,6.680131188771972e+01,-1.328068155288572e+01];
    const c = [-7.784894002430293e-03,-3.223964580411365e-01,-2.400758277161838e+00,-2.549732539343734e+00,4.374664141464968e+00,2.938163982698783e+00];
    const d = [7.784695709041462e-03,3.224671290700398e-01,2.445134137142996e+00,3.754408661907416e+00];
    const plow = 0.02425, phigh = 1 - plow;
    let q, r;
    if (p < plow) {{
      q = Math.sqrt(-2 * Math.log(p));
      return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1);
    }}
    if (p <= phigh) {{
      q = p - 0.5; r = q * q;
      return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q / (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1);
    }}
    q = Math.sqrt(-2 * Math.log(1 - p));
    return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1);
  }}

  function isFtseReady(m) {{
    return Boolean(m && m.ftse_em_candidate && m.adv_vnd >= 20e9 && m.free_float_pct >= 15 && m.foreign_room_left_pct > 0);
  }}

  function normalizeList(items) {{
    const s = items.reduce((a, x) => a + x.pct, 0) || 100;
    return items.map((x) => ({{ ticker: x.ticker, weight: x.pct / s }}));
  }}

  function runAuditJS(cfg) {{
    const n = ENGINE.dates.length;
    const weights = normalizeList(cfg.holdings);
    for (const h of weights) {{
      if (!ENGINE.asset_returns[h.ticker]) throw new Error(`Ticker '${{h.ticker}}' is outside browser VN30 universe. Use CLI '--source csv --metadata-file' for custom HOSE/HNX names.`);
    }}
    const r = new Array(n).fill(0);
    for (let t = 0; t < n; t++) {{
      let acc = 0;
      for (const h of weights) acc += h.weight * ENGINE.asset_returns[h.ticker][t];
      r[t] = acc;
    }}
    let prod = 1, peak = 1, maxDD = 0;
    const cumP = [0], cumB = [0], ddArr = [0];
    let prodB = 1;
    for (let t = 0; t < n; t++) {{
      prod *= (1 + r[t]);
      prodB *= (1 + ENGINE.benchmark_returns[t]);
      if (prod > peak) peak = prod;
      const dd = prod / peak - 1;
      if (dd < maxDD) maxDD = dd;
      cumP.push(prod - 1);
      cumB.push(prodB - 1);
      ddArr.push(dd);
    }}
    const annRet = Math.pow(Math.max(1e-6, prod), 252 / n) - 1;
    const meanR = r.reduce((a, b) => a + b, 0) / n;
    let varR = 0;
    for (const v of r) varR += (v - meanR) ** 2;
    const stdD = Math.sqrt(varR / Math.max(1, n - 1));
    const annVol = stdD * Math.sqrt(252);
    const rfD = 0.045 / 252;
    const meanEx = meanR - rfD;
    const grossSR = stdD > 1e-12 ? (meanEx / stdD) * Math.sqrt(252) : 0;

    let m3 = 0, m4 = 0;
    for (const v of r) {{ const dz = v - meanR; m3 += dz ** 3; m4 += dz ** 4; }}
    const skew = stdD > 1e-12 ? (m3 / n) / (stdD ** 3) : 0;
    const kurtP = stdD > 1e-12 ? (m4 / n) / (stdD ** 4) : 3;

    const losses = r.map((x) => -x).sort((a, b) => a - b);
    const q95Idx = Math.min(n - 1, Math.floor(0.95 * (n - 1)));
    const var95 = Math.max(0, losses[q95Idx]);
    const tail = losses.slice(q95Idx);
    const cvar95 = Math.max(var95, tail.reduce((a, b) => a + b, 0) / tail.length);

    const aumVnd = cfg.aumBn * 1e9;
    const positions = weights.map((h) => {{
      const m = ENGINE.universe[h.ticker];
      const posVal = aumVnd * h.weight;
      const maxExit = m.adv_vnd * 0.10;
      const dtlNorm = maxExit > 0 ? posVal / maxExit : 999;
      const dtlStress = dtlNorm * 2.5;
      const ar = ENGINE.asset_returns[h.ticker];
      const am = ar.reduce((a, b) => a + b, 0) / n;
      const av = Math.sqrt(ar.reduce((a, b) => a + (b - am) ** 2, 0) / Math.max(1, n - 1));
      const impactBps = m.adv_vnd > 0 ? 0.5 * Math.max(0.005, av) * Math.sqrt(posVal / m.adv_vnd) * 10000 : 1000;
      return {{ ticker: h.ticker, sector: m.sector, weight: h.weight, advVnd: m.adv_vnd, dtlNorm, dtlStress, impactBps, fol: m.foreign_room_left_pct, ftseReady: isFtseReady(m) }};
    }});
    const wDtlStress = positions.reduce((a, p) => a + p.weight * p.dtlStress, 0);
    const maxDtlStress = Math.max(...positions.map((p) => p.dtlStress));
    const pct5d = positions.reduce((a, p) => a + p.weight * Math.min(1, (5 * p.advVnd * 0.10) / (aumVnd * p.weight || 1)) * 100, 0);
    const liqGrade = (maxDtlStress > 15 || pct5d < 60) ? "D" : (maxDtlStress <= 2 && pct5d >= 95) ? "A" : (maxDtlStress <= 5 && pct5d >= 80) ? "B" : "C";
    const ftsePct = positions.filter((p) => p.ftseReady).reduce((a, p) => a + p.weight * 100, 0);
    const rtImpBps = 2 * positions.reduce((a, p) => a + p.weight * p.impactBps, 0);
    const estCostDragBps = (cfg.tcBps + rtImpBps) * cfg.turnover;

    const dragFrac = (cfg.tcBps / 10000) * cfg.turnover;
    const netRet = annRet - dragFrac;
    const netSR = stdD > 1e-12 ? ((meanEx * 252) - dragFrac) / annVol : 0;
    const srHat = stdD > 1e-12 ? meanEx / stdD : 0;
    const denomVar = Math.max(1e-6, 1 - skew * srHat + ((kurtP - 1) / 4) * (srHat ** 2));
    const seSr = Math.sqrt(denomVar / Math.max(1, n - 1));
    const psr = normCdf(srHat / seSr);
    let dsr = psr;
    if (cfg.trials > 1) {{
      const EULER = 0.5772156649;
      const sr0 = seSr * ((1 - EULER) * normInv(1 - 1 / cfg.trials) + EULER * normInv(1 - 1 / (cfg.trials * Math.E)));
      dsr = normCdf((srHat - sr0) / seSr);
    }}
    const gate = (srHat <= 0 || netSR <= 0) ? "FAIL" : (dsr >= 0.95 && netSR >= 0.5) ? "PASS" : (dsr >= 0.70 && netSR >= 0.3) ? "WARN" : "FAIL";
    const hhi = weights.reduce((a, h) => a + h.weight ** 2, 0);
    const effN = 1 / hhi;

    const runScenario = (title, map, defShock) => {{
      let imp = 0;
      for (const p of positions) imp += p.weight * (map[p.sector] ?? defShock);
      return {{ name: title, impactPct: imp, lossBn: Math.max(0, -imp * cfg.aumBn) }};
    }};
    const stresses = [
      runScenario("2022 Bond & Margin Crunch", CRUNCH_SHOCKS, -0.22),
      runScenario("Foreign EM Rebalance Outflow", FOREIGN_SHOCKS, -0.12),
      runScenario("VND FX & Rate Hike Shock", FX_SHOCKS, -0.12),
      {{ name: "Systemic 3x HOSE -7% Crash", impactPct: -0.21, lossBn: 0.21 * cfg.aumBn }},
    ];
    return {{ annRet, annVol, grossSR, netRet, netSR, psr, dsr, gate, maxDD, var95, cvar95, positions, wDtlStress, liqGrade, ftsePct, estCostDragBps, effN, stresses, cumP, cumB, ddArr }};
  }}

  function buildAutoFtseConfig(cfg) {{
    const wmap = {{}};
    for (const h of normalizeList(cfg.holdings)) {{
      if (isFtseReady(ENGINE.universe[h.ticker])) wmap[h.ticker] = Math.min(h.weight, 0.20);
    }}
    for (const sym of FTSE_ANCHORS) {{
      if (Object.keys(wmap).length >= 6) break;
      if (!(sym in wmap)) wmap[sym] = 0;
    }}
    const ordered = FTSE_ANCHORS.filter((s) => s in wmap);
    const added = ordered.filter((s) => wmap[s] === 0);
    for (const pool of [added, ordered]) {{
      const res = Math.max(0, 1 - Object.values(wmap).reduce((a, b) => a + b, 0));
      if (res <= 1e-9) break;
      const heads = pool.map((s) => Math.max(0, 0.20 - wmap[s]));
      const totH = heads.reduce((a, b) => a + b, 0);
      if (totH <= 1e-9) continue;
      const alloc = Math.min(res, totH);
      pool.forEach((s, i) => {{ wmap[s] += alloc * (heads[i] / totH); }});
    }}
    const newHoldings = Object.entries(wmap).filter(([, w]) => w > 1e-6).map(([ticker, w]) => ({{ ticker, pct: Number((w * 100).toFixed(2)) }}));
    return {{ ...cfg, name: `${{cfg.name}} (FTSE Rebalanced)`, turnover: Math.min(cfg.turnover, 1.5), holdings: newHoldings }};
  }}

  function renderHoldingsTable() {{
    const tb = el("self-holdings-tbl").querySelector("tbody");
    tb.innerHTML = "";
    HOLDINGS.forEach((h, i) => {{
      const tr = document.createElement("tr");
      const td1 = document.createElement("td"); td1.textContent = h.ticker;
      const td2 = document.createElement("td"); td2.className = "num";
      const inp = document.createElement("input");
      inp.type = "number"; inp.step = "0.5"; inp.min = "0.1"; inp.value = String(h.pct);
      inp.style.width = "76px"; inp.style.textAlign = "right";
      inp.addEventListener("change", () => {{ HOLDINGS[i].pct = Math.max(0.1, Number(inp.value) || 0); }});
      td2.appendChild(inp);
      const td3 = document.createElement("td"); td3.className = "num";
      const btn = document.createElement("button"); btn.type = "button"; btn.className = "act"; btn.style.padding = "3px 7px"; btn.textContent = "x";
      btn.addEventListener("click", () => {{ if (HOLDINGS.length > 1) {{ HOLDINGS.splice(i, 1); renderHoldingsTable(); }} }});
      td3.appendChild(btn);
      tr.append(td1, td2, td3);
      tb.appendChild(tr);
    }});
  }}

  function renderSelfChart(res) {{
    const wrap = el("self-chart");
    wrap.innerHTML = "";
    const w = 860, h = 230, padL = 48, padR = 14, padT = 16, padB = 26;
    const iw = w - padL - padR, ih = h - padT - padB;
    const minY = Math.min(-0.05, ...res.cumP, ...res.cumB, ...res.ddArr);
    const maxY = Math.max(0.05, ...res.cumP, ...res.cumB);
    const span = Math.max(0.02, maxY - minY);
    const sx = (i) => padL + (i / (res.cumP.length - 1)) * iw;
    const sy = (v) => padT + ((maxY - v) / span) * ih;
    const pth = (arr) => arr.map((v, i) => `${{i === 0 ? "M" : "L"}}${{sx(i).toFixed(1)}},${{sy(v).toFixed(1)}}`).join(" ");

    const ns = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(ns, "svg");
    svg.setAttribute("viewBox", `0 0 ${{w}} ${{h}}`);
    [
      [pth(res.ddArr), "rgba(239,68,68,0.65)", "1.4"],
      [pth(res.cumB), "#94a3b8", "1.7"],
      [pth(res.cumP), "#38bdf8", "2.4"],
    ].forEach(([d, stroke, sw]) => {{
      const p = document.createElementNS(ns, "path");
      p.setAttribute("d", d); p.setAttribute("fill", "none"); p.setAttribute("stroke", stroke); p.setAttribute("stroke-width", sw);
      svg.appendChild(p);
    }});
    [
      [8, padT + 10, `${{(maxY*100).toFixed(0)}}%`],
      [8, sy(0) + 4, "0%"],
      [8, h - padB, `${{(minY*100).toFixed(0)}}%`],
      [padL + 8, 13, "Blue: Portfolio | Slate: VNINDEX | Red: Drawdown"],
    ].forEach(([x, y, txt]) => {{
      const t = document.createElementNS(ns, "text");
      t.setAttribute("x", String(x)); t.setAttribute("y", String(y)); t.setAttribute("fill", "#94a3b8"); t.setAttribute("font-size", "11");
      t.textContent = txt; svg.appendChild(t);
    }});
    wrap.appendChild(svg);
  }}

  function currentCfg() {{
    return {{
      name: PORT_NAME,
      aumBn: Math.max(0.1, Number(el("self-aum").value) || 10),
      trials: Math.max(1, parseInt(el("self-trials").value || "1", 10)),
      tcBps: Math.max(0, Number(el("self-tc").value) || 0),
      turnover: Math.max(0, Number(el("self-turn").value) || 0),
      holdings: HOLDINGS.map((h) => ({{ ...h }})),
    }};
  }}

  function runSelf() {{
    showErr("");
    if (!ENGINE) return;
    try {{
      const cfg = currentCfg();
      const res = runAuditJS(cfg);
      el("self-title").textContent = `${{cfg.name}} (${{cfg.aumBn.toFixed(1)}}B VND)`;
      const setPill = (id, txt, cls) => {{ const e = el(id); e.textContent = txt; e.className = `pill ${{cls}}`; }};
      setPill("self-badge-gate", `GATE: ${{res.gate}}`, res.gate.toLowerCase());
      setPill("self-badge-liq", `LIQUIDITY: GRADE ${{res.liqGrade}}`, res.liqGrade <= "B" ? "pass" : res.liqGrade === "C" ? "warn" : "fail");
      setPill("self-badge-ftse", `FTSE READY: ${{res.ftsePct.toFixed(0)}}%`, res.ftsePct >= 70 ? "pass" : res.ftsePct >= 40 ? "warn" : "fail");

      const kpis = [
        ["Ann Gross / Net", `${{(res.annRet*100).toFixed(1)}}% / ${{(res.netRet*100).toFixed(1)}}%`, `Vol: ${{(res.annVol*100).toFixed(1)}}%`],
        ["Gross / Net SR", `${{res.grossSR.toFixed(2)}} / ${{res.netSR.toFixed(2)}}`, `Drag: ${{res.estCostDragBps.toFixed(1)}} bps/yr`],
        ["DSR / PSR", `${{res.dsr.toFixed(3)}} / ${{res.psr.toFixed(3)}}`, `${{cfg.trials}} trials tested`],
        ["MaxDD / CVaR95", `${{(res.maxDD*100).toFixed(1)}}% / ${{(res.cvar95*100).toFixed(1)}}%`, `Eff N: ${{res.effN.toFixed(2)}}`],
        ["HOSE Stress Exit", `${{res.wDtlStress.toFixed(2)}}d`, `FTSE Ready: ${{res.ftsePct.toFixed(0)}}%`],
      ];
      const kr = el("self-kpis"); kr.innerHTML = "";
      kpis.forEach(([k, v, s]) => {{
        const d = document.createElement("div"); d.className = "kpi";
        const dk = document.createElement("div"); dk.className = "k"; dk.textContent = k;
        const dv = document.createElement("div"); dv.className = "v"; dv.textContent = v;
        const ds = document.createElement("div"); ds.className = "s"; ds.textContent = s;
        d.append(dk, dv, ds); kr.appendChild(d);
      }});

      renderSelfChart(res);

      const pt = el("self-pos-tbody"); pt.innerHTML = "";
      res.positions.forEach((p) => {{
        const tr = document.createElement("tr");
        [[p.ticker,""],[`${{(p.weight*100).toFixed(1)}}%`,"num"],[`${{p.dtlStress.toFixed(2)}}d`,"num"],[`${{p.fol.toFixed(1)}}%`,"num"],[p.ftseReady?"READY":"BLOCKED",p.ftseReady?"pos":"neg"]].forEach(([tx, cl]) => {{
          const td = document.createElement("td"); td.textContent = tx; if (cl) td.className = cl; tr.appendChild(td);
        }});
        pt.appendChild(tr);
      }});

      const st = el("self-stress-tbody"); st.innerHTML = "";
      res.stresses.forEach((s) => {{
        const tr = document.createElement("tr");
        [[s.name,""],[`${{(s.impactPct*100).toFixed(2)}}%`,"num neg"],[`${{s.lossBn.toFixed(2)}}B`,"num"]].forEach(([tx, cl]) => {{
          const td = document.createElement("td"); td.textContent = tx; if (cl) td.className = cl; tr.appendChild(td);
        }});
        st.appendChild(tr);
      }});
    }} catch (err) {{
      showErr(err.message || String(err));
    }}
  }}

  function runSelfCompare() {{
    showErr("");
    try {{
      const baseCfg = currentCfg();
      const candCfg = buildAutoFtseConfig(baseCfg);
      const b = runAuditJS(baseCfg);
      const c = runAuditJS(candCfg);
      const rows = [
        ["FTSE EM Ready", `${{b.ftsePct.toFixed(1)}}%`, `${{c.ftsePct.toFixed(1)}}%`, `${{(c.ftsePct-b.ftsePct)>=0?"+":""}}${{(c.ftsePct-b.ftsePct).toFixed(1)}}%`],
        ["Net Sharpe", b.netSR.toFixed(2), c.netSR.toFixed(2), `${{(c.netSR-b.netSR)>=0?"+":""}}${{(c.netSR-b.netSR).toFixed(2)}}`],
        ["Est. Cost Drag (bps)", b.estCostDragBps.toFixed(1), c.estCostDragBps.toFixed(1), `${{(c.estCostDragBps-b.estCostDragBps)>=0?"+":""}}${{(c.estCostDragBps-b.estCostDragBps).toFixed(1)}}`],
        ["Effective N", b.effN.toFixed(2), c.effN.toFixed(2), `${{(c.effN-b.effN)>=0?"+":""}}${{(c.effN-b.effN).toFixed(2)}}`],
        ["2022 Bond Crunch Loss", `${{b.stresses[0].lossBn.toFixed(2)}}B`, `${{c.stresses[0].lossBn.toFixed(2)}}B`, `${{(c.stresses[0].lossBn-b.stresses[0].lossBn)>=0?"+":""}}${{(c.stresses[0].lossBn-b.stresses[0].lossBn).toFixed(2)}}B`],
      ];
      const tb = el("self-compare-tbody"); tb.innerHTML = "";
      rows.forEach(([m, bv, cv, dv]) => {{
        const tr = document.createElement("tr");
        [[m,""],[bv,"num"],[cv,"num"],[dv,"num"]].forEach(([tx, cl]) => {{
          const td = document.createElement("td"); td.textContent = tx; if (cl) td.className = cl; tr.appendChild(td);
        }});
        tb.appendChild(tr);
      }});
      el("self-compare-card").style.display = "block";
    }} catch (err) {{
      showErr(err.message || String(err));
    }}
  }}

  function parseCsvText(csvText, fileName) {{
    const lines = csvText.trim().split(/\\r?\\n/).filter((l) => l.trim());
    if (lines.length < 2) throw new Error("CSV must have header + at least 1 row.");
    const hdr = lines[0].replace(/^\\uFEFF/, "").split(",").map((c) => c.trim().toLowerCase());
    const tIdx = hdr.indexOf("ticker"), vIdx = hdr.indexOf("value_vnd"), wIdx = hdr.indexOf("weight");
    if (tIdx < 0 || (vIdx < 0 && wIdx < 0)) throw new Error("CSV header requires 'ticker' and ('value_vnd' or 'weight').");
    const parsed = [];
    const seen = new Set();
    for (let i = 1; i < lines.length; i++) {{
      const cols = lines[i].split(",");
      const sym = (cols[tIdx] || "").trim().toUpperCase();
      if (!sym) continue;
      if (seen.has(sym)) throw new Error(`Duplicate ticker '${{sym}}' in CSV.`);
      seen.add(sym);
      const raw = Number(((vIdx >= 0 ? cols[vIdx] : cols[wIdx]) || "").trim());
      if (!Number.isFinite(raw) || raw <= 0) throw new Error(`Invalid positive value for '${{sym}}'.`);
      parsed.push({{ ticker: sym, raw }});
    }}
    const tot = parsed.reduce((a, x) => a + x.raw, 0);
    if (vIdx >= 0) el("self-aum").value = (tot / 1e9).toFixed(2);
    HOLDINGS = parsed.map((x) => ({{ ticker: x.ticker, pct: Number(((x.raw / tot) * 100).toFixed(2)) }}));
    PORT_NAME = fileName ? fileName.replace(/\\.csv$/i, "") : "Uploaded Client CSV";
    el("self-compare-card").style.display = "none";
    renderHoldingsTable();
    runSelf();
  }}

  function loadPreset(key) {{
    const p = PRESETS[key];
    if (!p) return;
    PORT_NAME = p.name;
    el("self-aum").value = String(p.aumBn);
    el("self-trials").value = String(p.trials);
    el("self-tc").value = String(p.tcBps);
    el("self-turn").value = String(p.turnover);
    HOLDINGS = p.holdings.map((h) => ({{ ...h }}));
    el("self-compare-card").style.display = "none";
    renderHoldingsTable();
    runSelf();
  }}

  async function boot() {{
    // Tab switching
    document.querySelectorAll(".tab").forEach((btn) => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll(".tab").forEach((b) => b.classList.remove("active"));
        document.querySelectorAll(".pane").forEach((p) => p.classList.remove("active"));
        btn.classList.add("active");
        const target = el(btn.dataset.pane);
        target.classList.add("active");
        const ifr = target.querySelector("iframe[data-src]");
        if (ifr && !ifr.getAttribute("src")) ifr.setAttribute("src", ifr.dataset.src);
      }});
    }});

    const resp = await fetch("demo/universe-engine-data.json");
    if (!resp.ok) throw new Error("Could not load universe-engine-data.json");
    ENGINE = await resp.json();

    const sel = el("self-add-sym");
    Object.keys(ENGINE.universe).sort().forEach((sym) => {{
      const opt = document.createElement("option");
      opt.value = sym; opt.textContent = `${{sym}} — ${{ENGINE.universe[sym].sector}}`;
      sel.appendChild(opt);
    }});

    el("self-preset").addEventListener("change", (e) => loadPreset(e.target.value));
    el("btn-add-sym").addEventListener("click", () => {{
      const s = sel.value;
      if (!HOLDINGS.some((h) => h.ticker === s)) {{ HOLDINGS.push({{ ticker: s, pct: 10 }}); renderHoldingsTable(); }}
    }});
    el("btn-run-self").addEventListener("click", runSelf);
    el("btn-compare-self").addEventListener("click", runSelfCompare);
    el("btn-download-sample-csv").addEventListener("click", () => {{
      const csv = "ticker,value_vnd\\nVHM,17500000000\\nVND,12500000000\\nTCB,10000000000\\nGAS,10000000000\\n";
      const blob = new Blob([csv], {{ type: "text/csv" }});
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a"); a.href = url; a.download = "client_holdings_sample.csv"; a.click();
      URL.revokeObjectURL(url);
    }});

    const dz = el("csv-dropzone"), fi = el("csv-file-input");
    dz.addEventListener("click", () => fi.click());
    dz.addEventListener("dragover", (e) => {{ e.preventDefault(); dz.classList.add("drag"); }});
    dz.addEventListener("dragleave", () => dz.classList.remove("drag"));
    dz.addEventListener("drop", (e) => {{
      e.preventDefault(); dz.classList.remove("drag");
      const f = e.dataTransfer?.files?.[0];
      if (f) f.text().then((txt) => parseCsvText(txt, f.name)).catch((err) => showErr(err.message));
    }});
    fi.addEventListener("change", () => {{
      const f = fi.files?.[0];
      if (f) f.text().then((txt) => parseCsvText(txt, f.name)).catch((err) => showErr(err.message));
    }});

    loadPreset("retail");
  }}

  boot().catch((e) => showErr(e.message || String(e)));
}})();
</script>
</body>
</html>
"""
    (out_dir / "index.html").write_text(index_html, encoding="utf-8")
