"""Command-line interface for VN EM Risk Pulse (`vn-risk-pulse`)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from vn_em_risk_pulse.auditor import run_portfolio_audit
from vn_em_risk_pulse.comparator import compare_portfolios, suggest_ftse_rebalance
from vn_em_risk_pulse.data_provider import sample_vn30_portfolio
from vn_em_risk_pulse.deliver import deliver_client_package
from vn_em_risk_pulse.io_utils import load_portfolio_file, load_portfolio_from_csv
from vn_em_risk_pulse.models import AuditReport, ComparisonReport, PortfolioInput
from vn_em_risk_pulse.reporter import (
    render_comparison_html,
    render_comparison_markdown,
    render_html_report,
    render_markdown_report,
)
from vn_em_risk_pulse.showcase import build_showcase_site
from vn_em_risk_pulse.weekly_pulse import generate_weekly_pulse


def _write_report_bundle(report: AuditReport, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    json_payload = json.dumps(report.model_dump(mode="json"), indent=2, allow_nan=False)
    (out_dir / "audit.json").write_text(json_payload + "\n", encoding="utf-8")
    (out_dir / "audit.md").write_text(render_markdown_report(report), encoding="utf-8")
    (out_dir / "audit.html").write_text(render_html_report(report), encoding="utf-8")


def _write_comparison_bundle(comp: ComparisonReport, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    json_payload = json.dumps(comp.model_dump(mode="json"), indent=2, allow_nan=False)
    (out_dir / "comparison.json").write_text(json_payload + "\n", encoding="utf-8")
    (out_dir / "comparison.md").write_text(render_comparison_markdown(comp), encoding="utf-8")
    (out_dir / "comparison.html").write_text(render_comparison_html(comp), encoding="utf-8")


def _execute_audit(portfolio: PortfolioInput, out_dir: Path) -> int:
    try:
        report = run_portfolio_audit(portfolio)
    except Exception as exc:
        print(f"Audit failed: {exc}", file=sys.stderr)
        return 1
    _write_report_bundle(report, out_dir)
    print(
        f"[vn-risk-pulse] Audited '{portfolio.name}' -> Verdict={report.validation.gate_verdict}, "
        f"Liquidity={report.liquidity.liquidity_grade}, DSR={report.validation.dsr:.3f}, "
        f"Bundle written to {out_dir}"
    )
    return 0


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="vn-risk-pulse",
        description="Vietnam Emerging-Market Quant Audit, Liquidity & Tail-Risk Engine",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_sample = sub.add_parser("sample-case", help="Run flagship VN30 post-FTSE institutional sample audit.")
    p_sample.add_argument("--out-dir", type=Path, default=Path("out/sample-case"))
    p_sample.add_argument("--aum-vnd", type=float, default=None, help="Optional override for portfolio AUM in VND.")
    p_sample.add_argument("--num-trials", type=int, default=None, help="Optional override for backtest trial count.")
    p_sample.add_argument(
        "--source",
        choices=["offline", "vnstock", "csv"],
        default=None,
        help="Override market data provider (offline deterministic, local csv, or live vnstock).",
    )
    p_sample.add_argument("--prices-dir", type=Path, default=None, help="Directory of local <TICKER>.csv OHLCV files.")

    p_audit = sub.add_parser("audit", help="Run audit on a custom PortfolioInput JSON or CSV file.")
    p_audit.add_argument("--portfolio", type=Path, required=True, help="Path to PortfolioInput JSON or CSV file.")
    p_audit.add_argument("--out-dir", type=Path, default=Path("out/custom-audit"))
    p_audit.add_argument(
        "--source",
        choices=["offline", "vnstock", "csv"],
        default=None,
        help="Override market data provider specified in the portfolio JSON.",
    )
    p_audit.add_argument("--prices-dir", type=Path, default=None, help="Directory of local <TICKER>.csv OHLCV files.")
    p_audit.add_argument("--metadata-file", type=Path, default=None, help="Optional custom StockMetadata CSV overrides.")

    p_csv = sub.add_parser("import-csv", help="Import client holdings CSV (`ticker,value_vnd` or `weight`) and audit.")
    p_csv.add_argument("--csv", type=Path, required=True, help="Path to client CSV holdings file.")
    p_csv.add_argument("--name", default=None, help="Optional portfolio display name.")
    p_csv.add_argument("--aum-vnd", type=float, default=None, help="Optional AUM override in VND.")
    p_csv.add_argument("--num-trials", type=int, default=20, help="Backtest trial count for DSR check.")
    p_csv.add_argument("--tc-bps", type=float, default=40.0, help="Round-trip transaction cost in bps.")
    p_csv.add_argument("--turnover", type=float, default=2.0, help="Annual round-trip turnover.")
    p_csv.add_argument("--source", choices=["offline", "vnstock", "csv"], default="offline")
    p_csv.add_argument("--prices-dir", type=Path, default=None, help="Directory of local <TICKER>.csv OHLCV files.")
    p_csv.add_argument("--metadata-file", type=Path, default=None, help="Optional custom StockMetadata CSV overrides.")
    p_csv.add_argument("--out-dir", type=Path, default=Path("out/csv-audit"))

    p_del = sub.add_parser("deliver", help="Generate complete 6-file numbered Tier-1 client B2B delivery bundle.")
    p_del.add_argument("--client", required=True, help="Client organization / desk name.")
    p_del.add_argument("--csv", type=Path, required=True, help="Client holdings CSV or JSON file.")
    p_del.add_argument("--metadata-file", type=Path, default=None, help="Optional custom StockMetadata CSV overrides.")
    p_del.add_argument("--prices-dir", type=Path, default=None, help="Directory of local <TICKER>.csv OHLCV files.")
    p_del.add_argument("--source", choices=["offline", "vnstock", "csv"], default="offline")
    p_del.add_argument("--num-trials", type=int, default=20)
    p_del.add_argument("--tc-bps", type=float, default=40.0)
    p_del.add_argument("--turnover", type=float, default=2.0)
    p_del.add_argument("--fee", type=float, default=2000.0, help="Fixed SOW fee in USD.")
    p_del.add_argument("--out-dir", type=Path, default=Path("out/client-delivery"))

    p_wp = sub.add_parser("weekly-pulse", help="Generate automated weekly risk pulse HTML/JSON & bilingual LinkedIn post.")
    p_wp.add_argument("--out-dir", type=Path, default=Path("docs"))
    p_wp.add_argument("--source", choices=["offline", "vnstock", "csv"], default="offline")
    p_wp.add_argument("--prices-dir", type=Path, default=None)

    p_cmp = sub.add_parser("compare", help="Compare baseline portfolio vs candidate or auto FTSE rebalance.")
    p_cmp.add_argument("--baseline", type=Path, required=True, help="Baseline JSON or CSV portfolio.")
    p_cmp.add_argument("--candidate", type=Path, default=None, help="Optional candidate JSON or CSV portfolio.")
    p_cmp.add_argument("--auto-ftse", action="store_true", help="Generate diversified FTSE-ready candidate automatically.")
    p_cmp.add_argument("--max-weight", type=float, default=0.20, help="Single-name cap for auto FTSE rebalance.")
    p_cmp.add_argument("--out-dir", type=Path, default=Path("out/comparison"))

    p_show = sub.add_parser("build-showcase", help="Generate static GitHub Pages showcase site in out-dir.")
    p_show.add_argument("--out-dir", type=Path, default=Path("docs"))

    p_serve = sub.add_parser("serve", help="Start the FastAPI server and interactive dashboard.")
    p_serve.add_argument("--host", default="127.0.0.1")
    p_serve.add_argument("--port", type=int, default=8000)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "sample-case":
        portfolio = sample_vn30_portfolio()
        updates: dict[str, object] = {}
        if args.aum_vnd is not None:
            updates["aum_vnd"] = args.aum_vnd
        if args.num_trials is not None:
            updates["num_trials"] = args.num_trials
        if args.source is not None:
            updates["data_source"] = args.source
        if args.prices_dir is not None:
            updates["prices_dir"] = str(args.prices_dir)
        if updates:
            portfolio = portfolio.model_copy(update=updates)
        return _execute_audit(portfolio, args.out_dir)

    if args.command == "audit":
        if not args.portfolio.exists():
            print(f"Error: portfolio file not found: {args.portfolio}", file=sys.stderr)
            return 2
        try:
            portfolio = load_portfolio_file(
                args.portfolio,
                data_source=args.source,
                prices_dir=str(args.prices_dir) if args.prices_dir is not None else None,
                metadata_file=str(args.metadata_file) if args.metadata_file is not None else None,
            )
        except Exception as exc:
            print(f"Audit failed: {exc}", file=sys.stderr)
            return 1
        return _execute_audit(portfolio, args.out_dir)

    if args.command == "import-csv":
        if not args.csv.exists():
            print(f"Error: CSV file not found: {args.csv}", file=sys.stderr)
            return 2
        try:
            portfolio = load_portfolio_from_csv(
                args.csv,
                name=args.name,
                aum_vnd=args.aum_vnd,
                num_trials=args.num_trials,
                tc_bps_round_trip=args.tc_bps,
                annualized_turnover=args.turnover,
                data_source=args.source,
                prices_dir=str(args.prices_dir) if args.prices_dir is not None else None,
                metadata_file=str(args.metadata_file) if args.metadata_file is not None else None,
            )
        except Exception as exc:
            print(f"CSV import failed: {exc}", file=sys.stderr)
            return 1
        return _execute_audit(portfolio, args.out_dir)

    if args.command == "deliver":
        if not args.csv.exists():
            print(f"Error: holdings file not found: {args.csv}", file=sys.stderr)
            return 2
        try:
            audit_rep, comp_rep = deliver_client_package(
                client_name=args.client,
                holdings_path=args.csv,
                out_dir=args.out_dir,
                metadata_file=args.metadata_file,
                prices_dir=args.prices_dir,
                data_source=args.source,
                num_trials=args.num_trials,
                tc_bps_round_trip=args.tc_bps,
                turnover=args.turnover,
                fee_usd=args.fee,
            )
        except Exception as exc:
            print(f"Delivery generation failed: {exc}", file=sys.stderr)
            return 1
        print(
            f"[vn-risk-pulse] Delivered 6-file bundle for '{args.client}' -> "
            f"FTSE={comp_rep.baseline.liquidity.ftse_investable_weight_pct:.0f}%->{comp_rep.candidate.liquidity.ftse_investable_weight_pct:.0f}%, "
            f"Verdict={audit_rep.validation.gate_verdict}, Output={args.out_dir}"
        )
        return 0

    if args.command == "weekly-pulse":
        try:
            comp_rep = generate_weekly_pulse(
                args.out_dir,
                data_source=args.source,
                prices_dir=args.prices_dir,
            )
        except Exception as exc:
            print(f"Weekly pulse failed: {exc}", file=sys.stderr)
            return 1
        print(
            f"[vn-risk-pulse] Generated weekly pulse & bilingual post in {args.out_dir} "
            f"(FTSE delta={comp_rep.deltas.delta_ftse_investable_weight_pct:+.1f}%)"
        )
        return 0

    if args.command == "compare":
        if not args.baseline.exists():
            print(f"Error: baseline file not found: {args.baseline}", file=sys.stderr)
            return 2
        try:
            baseline = load_portfolio_file(args.baseline)
            if args.candidate is not None:
                candidate = load_portfolio_file(args.candidate)
            elif args.auto_ftse:
                candidate = suggest_ftse_rebalance(baseline, max_single_weight=args.max_weight)
            else:
                raise ValueError("Provide --candidate <file> or pass --auto-ftse.")
            comp = compare_portfolios(baseline, candidate)
        except Exception as exc:
            print(f"Comparison failed: {exc}", file=sys.stderr)
            return 1

        _write_comparison_bundle(comp, args.out_dir)
        print(
            f"[vn-risk-pulse] Compared '{baseline.name}' vs '{candidate.name}' -> "
            f"FTSE={comp.baseline.liquidity.ftse_investable_weight_pct:.0f}%->{comp.candidate.liquidity.ftse_investable_weight_pct:.0f}%, "
            f"Bundle written to {args.out_dir}"
        )
        return 0

    if args.command == "build-showcase":
        build_showcase_site(args.out_dir)
        print(f"[vn-risk-pulse] Static showcase site written to {args.out_dir}")
        return 0

    if args.command == "serve":
        import uvicorn

        uvicorn.run("vn_em_risk_pulse.api:app", host=args.host, port=args.port, reload=False)
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
