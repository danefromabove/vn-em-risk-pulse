"""FastAPI REST service and zero-build web dashboard for VN EM Risk Pulse."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse

from vn_em_risk_pulse import __version__
from vn_em_risk_pulse.auditor import run_portfolio_audit
from vn_em_risk_pulse.comparator import compare_portfolios, suggest_ftse_rebalance
from vn_em_risk_pulse.data_provider import VN30_UNIVERSE, StockMetadata, sample_vn30_portfolio
from vn_em_risk_pulse.models import AuditReport, CompareRequest, ComparisonReport, PortfolioInput
from vn_em_risk_pulse.reporter import render_comparison_html, render_html_report

STATIC_DIR = Path(__file__).resolve().parent / "static"


def _audit_or_http_error(portfolio: PortfolioInput) -> AuditReport:
    try:
        return run_portfolio_audit(portfolio)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


def _compare_or_http_error(req: CompareRequest) -> ComparisonReport:
    try:
        if req.candidate is not None:
            candidate = req.candidate
        elif req.auto_ftse_rebalance:
            candidate = suggest_ftse_rebalance(
                req.baseline,
                max_single_weight=req.max_single_weight,
                min_effective_n=req.min_effective_n,
                max_turnover=req.max_turnover,
            )
        else:
            raise ValueError("Must provide a candidate portfolio or enable auto_ftse_rebalance.")
        return compare_portfolios(req.baseline, candidate)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


def create_app() -> FastAPI:
    """Construct the configured FastAPI application."""
    application = FastAPI(
        title="VN EM Risk Pulse API",
        version=__version__,
        description="Vietnam Emerging-Market Quant Audit, Liquidity & Tail-Risk Engine",
    )

    @application.get("/", response_class=HTMLResponse, include_in_schema=False)
    def index() -> HTMLResponse:
        html_path = STATIC_DIR / "index.html"
        return HTMLResponse(content=html_path.read_text(encoding="utf-8"))

    @application.get("/api/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "version": __version__}

    @application.get("/api/universe", response_model=list[StockMetadata])
    def universe() -> list[StockMetadata]:
        return [VN30_UNIVERSE[sym] for sym in sorted(VN30_UNIVERSE)]

    @application.get("/api/sample-portfolio", response_model=PortfolioInput)
    def sample_portfolio() -> PortfolioInput:
        return sample_vn30_portfolio()

    @application.post("/api/audit", response_model=AuditReport)
    def audit_portfolio(portfolio: PortfolioInput) -> AuditReport:
        return _audit_or_http_error(portfolio)

    @application.post("/api/report/html", response_class=HTMLResponse)
    def audit_html_report(portfolio: PortfolioInput) -> HTMLResponse:
        report = _audit_or_http_error(portfolio)
        return HTMLResponse(
            content=render_html_report(report),
            headers={"Content-Disposition": 'inline; filename="vn-em-risk-pulse-audit.html"'},
        )

    @application.post("/api/compare", response_model=ComparisonReport)
    def compare_portfolio_endpoint(req: CompareRequest) -> ComparisonReport:
        return _compare_or_http_error(req)

    @application.post("/api/compare/html", response_class=HTMLResponse)
    def compare_html_report(req: CompareRequest) -> HTMLResponse:
        comp = _compare_or_http_error(req)
        return HTMLResponse(
            content=render_comparison_html(comp),
            headers={"Content-Disposition": 'inline; filename="vn-em-risk-pulse-comparison.html"'},
        )

    return application


app = create_app()
