"""Tests for end-to-end portfolio auditor and XSS-safe Markdown/HTML reporters."""

import json
import pytest

from vn_em_risk_pulse.auditor import run_portfolio_audit
from vn_em_risk_pulse.data_provider import sample_vn30_portfolio
from vn_em_risk_pulse.models import Holding, PortfolioInput
from vn_em_risk_pulse.reporter import render_html_report, render_markdown_report


def test_run_portfolio_audit_produces_strict_json_and_recommendations() -> None:
    concentrated = PortfolioInput(
        name="High Risk Concentrated Portfolio",
        aum_vnd=50_000_000_000.0,
        holdings=[
            Holding(ticker="VHM", weight=0.60),
            Holding(ticker="GAS", weight=0.40),
        ],
        num_trials=200,
        tc_bps_round_trip=40.0,
        annualized_turnover=3.0,
    )
    report = run_portfolio_audit(concentrated)
    raw = json.dumps(report.model_dump(mode="json"), allow_nan=False)
    assert "VHM" in raw
    assert "GAS" in raw
    assert len(report.stress_tests) == 4
    assert len(report.actionable_recommendations) >= 2
    assert len(report.warnings) >= 1
    assert report.liquidity.ftse_investable_weight_pct < 70.0


def test_markdown_and_html_reporters_escape_xss_payloads() -> None:
    xss_payload = "<script>alert('xss')</script>"
    p = sample_vn30_portfolio().model_copy(update={"name": f"Client {xss_payload}"})
    report = run_portfolio_audit(p)

    md = render_markdown_report(report)
    html_out = render_html_report(report)

    assert "VN30" in md
    assert "2022 Bond & Margin Liquidity Crunch" in md
    assert "DSR" in md

    assert xss_payload not in html_out
    assert "&lt;script&gt;alert(&#x27;xss&#x27;)&lt;/script&gt;" in html_out
    assert "<!DOCTYPE html>" in html_out
    assert report.validation.gate_verdict in html_out
