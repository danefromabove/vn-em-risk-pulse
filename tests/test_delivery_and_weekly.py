"""Tests for custom metadata CSV overrides, B2B client delivery bundles, and weekly pulse generator."""

import json
from pathlib import Path

import pytest

from vn_em_risk_pulse.auditor import run_portfolio_audit
from vn_em_risk_pulse.deliver import deliver_client_package
from vn_em_risk_pulse.io_utils import load_metadata_csv
from vn_em_risk_pulse.models import Holding, PortfolioInput
from vn_em_risk_pulse.weekly_pulse import generate_weekly_pulse


def test_load_metadata_csv_and_override_in_audit(tmp_path: Path) -> None:
    meta_csv = tmp_path / "custom_meta.csv"
    meta_csv.write_text(
        "ticker,name,sector,adv_vnd,free_float_pct,foreign_room_left_pct,ftse_em_candidate\n"
        "TCB,Techcombank,Banking,650000000000,72.0,5.0,true\n",
        encoding="utf-8",
    )

    loaded = load_metadata_csv(meta_csv)
    assert "TCB" in loaded
    assert loaded["TCB"].adv_vnd == pytest.approx(650_000_000_000.0)
    assert loaded["TCB"].foreign_room_left_pct == pytest.approx(5.0)
    assert loaded["TCB"].ftse_em_candidate is True

    p = PortfolioInput(
        name="Override Test",
        aum_vnd=10_000_000_000.0,
        holdings=[Holding(ticker="TCB", weight=0.5), Holding(ticker="FPT", weight=0.5)],
        metadata_file=str(meta_csv),
    )
    report = run_portfolio_audit(p)
    tcb_pos = next(pos for pos in report.liquidity.positions if pos.ticker == "TCB")
    assert tcb_pos.adv_vnd == pytest.approx(650_000_000_000.0)
    assert tcb_pos.ftse_em_ready is True
    assert report.liquidity.ftse_investable_weight_pct == pytest.approx(100.0)


def test_deliver_client_package_writes_complete_numbered_bundle(tmp_path: Path) -> None:
    sample_csv = Path(__file__).resolve().parents[1] / "examples" / "client_holdings_sample.csv"
    out_dir = tmp_path / "client_pack"

    deliver_client_package(
        client_name="Saigon Capital <script>x</script>",
        holdings_path=sample_csv,
        out_dir=out_dir,
        num_trials=250,
        turnover=6.0,
        fee_usd=2500.0,
    )

    expected = (
        "01-risk-audit.html",
        "02-before-after-ftse.html",
        "03-executive-brief-vi-en.md",
        "04-sow-contract-draft.md",
        "05-raw-audit.json",
        "06-raw-comparison.json",
    )
    for fn in expected:
        assert (out_dir / fn).is_file(), f"Missing delivery artifact: {fn}"

    audit_html = (out_dir / "01-risk-audit.html").read_text(encoding="utf-8")
    comp_html = (out_dir / "02-before-after-ftse.html").read_text(encoding="utf-8")
    assert "@media print" in audit_html
    assert "@media print" in comp_html
    assert "<script>x</script>" not in audit_html
    assert "&lt;script&gt;x&lt;/script&gt;" in audit_html

    sow_md = (out_dir / "04-sow-contract-draft.md").read_text(encoding="utf-8")
    assert "Saigon Capital" in sow_md
    assert "50%" in sow_md
    assert "54/2019/QH14" in sow_md
    assert "363/2026" in sow_md

    for jfn in ("05-raw-audit.json", "06-raw-comparison.json"):
        parsed = json.loads((out_dir / jfn).read_text(encoding="utf-8"))
        json.dumps(parsed, allow_nan=False)


def test_generate_weekly_pulse_writes_bilingual_post_and_html(tmp_path: Path) -> None:
    site_dir = tmp_path / "docs"
    generate_weekly_pulse(site_dir)

    latest_post = site_dir / "weekly" / "latest-post.md"
    weekly_html = site_dir / "demo" / "weekly-pulse.html"
    weekly_json = site_dir / "demo" / "weekly-pulse.json"

    assert latest_post.is_file()
    assert weekly_html.is_file()
    assert weekly_json.is_file()

    post_text = latest_post.read_text(encoding="utf-8")
    assert "English" in post_text and ("Tiếng Việt" in post_text or "Bản Tiếng Việt" in post_text)
    assert "<!DOCTYPE html>" in weekly_html.read_text(encoding="utf-8")
    parsed = json.loads(weekly_json.read_text(encoding="utf-8"))
    json.dumps(parsed, allow_nan=False)
