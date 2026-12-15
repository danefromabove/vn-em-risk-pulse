"""Command-line interface for VN EM Risk Pulse (`vn-risk-pulse`)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from vn_em_risk_pulse.auditor import run_portfolio_audit
from vn_em_risk_pulse.data_provider import sample_vn30_portfolio
from vn_em_risk_pulse.models import AuditReport, PortfolioInput
from vn_em_risk_pulse.reporter import render_html_report, render_markdown_report


def _write_report_bundle(report: AuditReport, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "audit.json"
    md_path = out_dir / "audit.md"
    html_path = out_dir / "audit.html"

    json_payload = json.dumps(report.model_dump(mode="json"), indent=2, allow_nan=False)
    json_path.write_text(json_payload + "\n", encoding="utf-8")
    md_path.write_text(render_markdown_report(report), encoding="utf-8")
    html_path.write_text(render_html_report(report), encoding="utf-8")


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
        choices=["offline", "vnstock"],
        default=None,
        help="Override market data provider (offline deterministic or live vnstock).",
    )

    p_audit = sub.add_parser("audit", help="Run audit on a custom PortfolioInput JSON file.")
    p_audit.add_argument("--portfolio", type=Path, required=True, help="Path to PortfolioInput JSON file.")
    p_audit.add_argument("--out-dir", type=Path, default=Path("out/custom-audit"))
    p_audit.add_argument(
        "--source",
        choices=["offline", "vnstock"],
        default=None,
        help="Override market data provider specified in the portfolio JSON.",
    )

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
        if updates:
            portfolio = portfolio.model_copy(update=updates)

        try:
            report = run_portfolio_audit(portfolio)
        except Exception as exc:
            print(f"Audit failed: {exc}", file=sys.stderr)
            return 1

        _write_report_bundle(report, args.out_dir)
        print(
            f"[vn-risk-pulse] Audited '{portfolio.name}' -> Verdict={report.validation.gate_verdict}, "
            f"Liquidity={report.liquidity.liquidity_grade}, DSR={report.validation.dsr:.3f}, "
            f"Bundle written to {args.out_dir}"
        )
        return 0

    if args.command == "audit":
        if not args.portfolio.exists():
            print(f"Error: portfolio file not found: {args.portfolio}", file=sys.stderr)
            return 2
        try:
            portfolio = PortfolioInput.model_validate_json(args.portfolio.read_text(encoding="utf-8"))
            if args.source is not None:
                portfolio = portfolio.model_copy(update={"data_source": args.source})
            report = run_portfolio_audit(portfolio)
        except Exception as exc:
            print(f"Audit failed: {exc}", file=sys.stderr)
            return 1

        _write_report_bundle(report, args.out_dir)
        print(
            f"[vn-risk-pulse] Audited '{portfolio.name}' -> Verdict={report.validation.gate_verdict}, "
            f"Liquidity={report.liquidity.liquidity_grade}, DSR={report.validation.dsr:.3f}, "
            f"Bundle written to {args.out_dir}"
        )
        return 0

    if args.command == "serve":
        import uvicorn

        uvicorn.run("vn_em_risk_pulse.api:app", host=args.host, port=args.port, reload=False)
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
