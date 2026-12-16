"""Automated weekly risk pulse generator (`vn-risk-pulse weekly-pulse`)."""

from __future__ import annotations

import html
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from vn_em_risk_pulse.auditor import run_portfolio_audit
from vn_em_risk_pulse.comparator import compare_portfolios, suggest_ftse_rebalance
from vn_em_risk_pulse.data_provider import sample_vn30_portfolio
from vn_em_risk_pulse.models import AuditReport, ComparisonReport, Holding, PortfolioInput
from vn_em_risk_pulse.site_config import load_site_config


def _retail_profile(
    data_source: Literal["offline", "vnstock", "csv"] = "offline",
    prices_dir: Path | None = None,
) -> PortfolioInput:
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
        data_source=data_source,
        prices_dir=str(prices_dir) if prices_dir is not None else None,
    )


def _inst_500b_profile(
    data_source: Literal["offline", "vnstock", "csv"] = "offline",
    prices_dir: Path | None = None,
) -> PortfolioInput:
    return PortfolioInput(
        name="FTSE Secondary EM 500B Block Mandate",
        aum_vnd=500_000_000_000.0,
        holdings=[
            Holding(ticker="HPG", weight=0.22),
            Holding(ticker="FPT", weight=0.18),
            Holding(ticker="VCB", weight=0.15),
            Holding(ticker="VHM", weight=0.15),
            Holding(ticker="SSI", weight=0.12),
            Holding(ticker="VNM", weight=0.10),
            Holding(ticker="MWG", weight=0.08),
        ],
        benchmark="VNINDEX",
        num_trials=8,
        tc_bps_round_trip=30.0,
        adv_participation_cap=0.10,
        annualized_turnover=1.0,
        data_source=data_source,
        prices_dir=str(prices_dir) if prices_dir is not None else None,
    )


def _render_weekly_post(
    stamp: str,
    core: AuditReport,
    inst: AuditReport,
    comp: ComparisonReport,
    showcase_url: str,
) -> str:
    d = comp.deltas
    ret = comp.baseline
    return f"""# Weekly Vietnam EM Risk Pulse — {stamp}

Generated automatically by `vn-risk-pulse weekly-pulse` (`source={core.data_source}`, window `{core.period_start}` -> `{core.period_end}`).

---

## English Post (Ready for LinkedIn / Quant Communities)

Weekly Vietnam Post-FTSE Risk Snapshot ({stamp}, `{core.period_start}` to `{core.period_end}`, `{core.data_source}` mode):

1. **AUM Scaling Cliff (`10B -> 500B VND`):**
   - `VN30 Core (10B VND)`: Gross `{core.risk.annualized_return:.2%}` / Net `{core.validation.net_annual_return_at_base_tc:.2%}` (Net Sharpe `{core.validation.net_sharpe_at_base_tc:.2f}`), **Liquidity Grade {core.liquidity.liquidity_grade}** (`{core.liquidity.weighted_dtl_stress:.2f}d` stress DTL), `{core.liquidity.ftse_investable_weight_pct:.0f}%` FTSE ready.
   - `FTSE EM Block (500B VND)`: Liquidity drops to **Grade {inst.liquidity.liquidity_grade}** (`{inst.liquidity.weighted_dtl_stress:.2f}d` weighted, **`{inst.liquidity.max_position_dtl_stress:.2f}d`** worst-name HOSE -7% exit, `{inst.liquidity.pct_liquidated_in_1d:.1f}%` 1-day capacity).
2. **Turnover Cost Drag & FTSE Rebalance:**
   - `Retail Concentrated (50B VND)`: `{ret.liquidity.ftse_investable_weight_pct:.1f}%` FTSE ready, `{ret.liquidity.estimated_annual_cost_drag_bps:.1f} bps` annual cost drag, Net Sharpe `{ret.validation.net_sharpe_at_base_tc:.2f}`, `DSR = {ret.validation.dsr:.3f}` (`{ret.validation.num_trials}` trials).
   - Auto FTSE Rebalance shifts FTSE readiness `{d.delta_ftse_investable_weight_pct:+.1f}%`, trims cost drag `{d.delta_annual_cost_drag_bps:+.1f} bps`, boosts Net Sharpe `{d.delta_net_sharpe:+.2f}`, and cuts 2022 Bond Crunch loss by `{d.delta_bond_crunch_loss_vnd / 1e9:+.2f}B VND`.

Run your own CSV directly in the browser (no upload required): {showcase_url}

*Diagnostic software analytics only; not investment advice.*

---

## Bản Tiếng Việt (Đăng LinkedIn / Cộng Đồng Quant)

Bản tin Rủi ro Danh mục VN30 Hậu FTSE Tuần `{stamp}` (cửa sổ `{core.period_start}` → `{core.period_end}`, nguồn `{core.data_source}`):

1. **Độ trễ thanh khoản theo quy mô vốn (`10 tỷ -> 500 tỷ VND`):**
   - Rổ `VN30 Core (10 tỷ)`: Lãi gộp `{core.risk.annualized_return:.2%}` / ròng `{core.validation.net_annual_return_at_base_tc:.2%}` (Net Sharpe `{core.validation.net_sharpe_at_base_tc:.2f}`), **Grade {core.liquidity.liquidity_grade}** (`{core.liquidity.weighted_dtl_stress:.2f}` ngày thoát stress), `{core.liquidity.ftse_investable_weight_pct:.0f}%` đạt chuẩn FTSE EM.
   - Rổ `FTSE Block (500 tỷ)`: Thanh khoản hạ xuống **Grade {inst.liquidity.liquidity_grade}** (`{inst.liquidity.weighted_dtl_stress:.2f}` ngày bình quân, mã kẹt nhất **`{inst.liquidity.max_position_dtl_stress:.2f}` ngày** khi sàn HOSE -7%, thoát 1 ngày chỉ đạt `{inst.liquidity.pct_liquidated_in_1d:.1f}%`).
2. **Chi phí ẩn & hiệu quả Tái cân bằng chuẩn FTSE:**
   - Rổ tập trung `50 tỷ VND`: Chỉ đạt `{ret.liquidity.ftse_investable_weight_pct:.1f}%` FTSE EM, phí ẩn **`{ret.liquidity.estimated_annual_cost_drag_bps:.1f}` bps/năm**, Net Sharpe `{ret.validation.net_sharpe_at_base_tc:.2f}`, `DSR = {ret.validation.dsr:.3f}`.
   - Sau tái cân bằng chuẩn FTSE: tỷ lệ FTSE tăng `{d.delta_ftse_investable_weight_pct:+.1f}%`, chi phí ẩn giảm `{d.delta_annual_cost_drag_bps:+.1f} bps`, Net Sharpe cải thiện `{d.delta_net_sharpe:+.2f}`, mức lỗ stress 2022 giảm `{d.delta_bond_crunch_loss_vnd / 1e9:+.2f} tỷ VND`.

Kéo thả file CSV danh mục kiểm tra trực tiếp trên trình duyệt tại: {showcase_url}

*Lưu ý: Công cụ phần mềm đo lường rủi ro định lượng, không phải tư vấn đầu tư chứng khoán.*
"""


def _render_weekly_html(
    stamp: str,
    core: AuditReport,
    inst: AuditReport,
    comp: ComparisonReport,
) -> str:
    esc = html.escape
    ret = comp.baseline
    cand = comp.candidate
    rows = [
        core,
        inst,
        ret,
        cand,
    ]
    tr_html = "\n".join(
        f"<tr><td><strong>{esc(r.portfolio.name)}</strong></td>"
        f"<td class='num'>{r.portfolio.aum_vnd / 1e9:,.1f}B</td>"
        f"<td class='num'>{r.risk.annualized_return:.2%}</td>"
        f"<td class='num'>{r.validation.net_sharpe_at_base_tc:.2f}</td>"
        f"<td><strong>Grade {esc(r.liquidity.liquidity_grade)}</strong> ({r.liquidity.weighted_dtl_stress:.2f}d)</td>"
        f"<td class='num'>{r.liquidity.ftse_investable_weight_pct:.1f}%</td>"
        f"<td class='num'>{r.liquidity.estimated_annual_cost_drag_bps:.1f} bps</td>"
        f"<td class='num'>{r.validation.dsr:.3f} ({r.validation.num_trials}t)</td>"
        f"<td>{esc(r.validation.gate_verdict)}</td></tr>"
        for r in rows
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Weekly Vietnam EM Risk Pulse — {esc(stamp)}</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: #0b1120; color: #e5e7eb; margin: 0; padding: 28px; line-height: 1.5; }}
  h1 {{ margin: 0 0 6px; font-size: 22px; color: #f8fafc; }}
  .meta {{ font-size: 13px; color: #94a3b8; margin-bottom: 18px; }}
  table {{ width: 100%; border-collapse: collapse; background: #111827; border: 1px solid #1f2937; border-radius: 10px; overflow: hidden; font-size: 13px; }}
  th, td {{ padding: 10px 12px; border-bottom: 1px solid #1f2937; text-align: left; }}
  th {{ background: #0f172a; color: #94a3b8; text-transform: uppercase; font-size: 11px; }}
  td.num, th.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  .notes {{ margin-top: 16px; background: #111827; border: 1px solid #1f2937; border-radius: 10px; padding: 14px 18px; font-size: 13px; color: #cbd5e1; }}
  @media print {{ body {{ background: #fff !important; color: #0f172a !important; }} table, .notes {{ background: #f8fafc !important; border-color: #cbd5e1 !important; }} }}
</style>
</head>
<body>
  <h1>Weekly Vietnam EM Risk Pulse ({esc(stamp)})</h1>
  <div class="meta">Source: {esc(core.data_source)} &middot; Window: {esc(core.period_start)} to {esc(core.period_end)} ({core.observations} sessions)</div>
  <table>
    <thead>
      <tr>
        <th>Mandate / Strategy</th><th class="num">AUM</th><th class="num">Gross Ret</th><th class="num">Net SR</th>
        <th>HOSE Liquidity Stress</th><th class="num">FTSE Ready</th><th class="num">Annual Drag</th><th class="num">DSR</th><th>Gate</th>
      </tr>
    </thead>
    <tbody>{tr_html}</tbody>
  </table>
  <div class="notes">
    <strong>Weekly Automated Highlights:</strong>
    <ul>{"".join(f"<li>{esc(h)}</li>" for h in comp.summary_highlights)}</ul>
  </div>
</body>
</html>
"""


def generate_weekly_pulse(
    out_dir: Path,
    data_source: Literal["offline", "vnstock", "csv"] = "offline",
    prices_dir: Path | None = None,
) -> ComparisonReport:
    """Compute weekly risk pulse benchmarks and emit bilingual post + HTML/JSON digest."""
    cfg = load_site_config()
    demo_dir = out_dir / "demo"
    weekly_dir = out_dir / "weekly"
    demo_dir.mkdir(parents=True, exist_ok=True)
    weekly_dir.mkdir(parents=True, exist_ok=True)

    core_cfg = sample_vn30_portfolio().model_copy(
        update={
            "data_source": data_source,
            "prices_dir": str(prices_dir) if prices_dir is not None else None,
        }
    )
    inst_cfg = _inst_500b_profile(data_source=data_source, prices_dir=prices_dir)
    retail_cfg = _retail_profile(data_source=data_source, prices_dir=prices_dir)

    core_rep = run_portfolio_audit(core_cfg)
    inst_rep = run_portfolio_audit(inst_cfg)
    rebal_cfg = suggest_ftse_rebalance(retail_cfg)
    comp = compare_portfolios(retail_cfg, rebal_cfg)

    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    (weekly_dir / "latest-post.md").write_text(
        _render_weekly_post(stamp, core_rep, inst_rep, comp, cfg.showcase_url),
        encoding="utf-8",
    )
    (demo_dir / "weekly-pulse.html").write_text(
        _render_weekly_html(stamp, core_rep, inst_rep, comp),
        encoding="utf-8",
    )

    bundle = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "week_date": stamp,
        "core_10b": core_rep.model_dump(mode="json"),
        "inst_500b": inst_rep.model_dump(mode="json"),
        "retail_vs_ftse": comp.model_dump(mode="json"),
    }
    (demo_dir / "weekly-pulse.json").write_text(
        json.dumps(bundle, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    return comp
