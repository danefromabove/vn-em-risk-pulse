"""Tests for FastAPI HTTP endpoints, dashboard asset delivery, and CLI commands."""

import json
from pathlib import Path

from fastapi.testclient import TestClient

from vn_em_risk_pulse.api import app
from vn_em_risk_pulse.cli import main as cli_main

client = TestClient(app)


def test_api_health_universe_and_dashboard_html() -> None:
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"

    uni = client.get("/api/universe")
    assert uni.status_code == 200
    tickers = {item["ticker"] for item in uni.json()}
    assert {"FPT", "VCB", "HPG", "SSI"}.issubset(tickers)

    sample = client.get("/api/sample-portfolio")
    assert sample.status_code == 200
    assert len(sample.json()["holdings"]) == 8

    home = client.get("/")
    assert home.status_code == 200
    assert "text/html" in home.headers["content-type"]
    assert "VN EM Risk Pulse" in home.text


def test_api_audit_and_error_status_codes() -> None:
    sample_payload = client.get("/api/sample-portfolio").json()

    audit_resp = client.post("/api/audit", json=sample_payload)
    assert audit_resp.status_code == 200
    data = audit_resp.json()
    assert data["observations"] > 700
    assert len(data["stress_tests"]) == 4
    # Re-serialize strictly to confirm zero NaN/Inf anywhere in API payload
    json.dumps(data, allow_nan=False)

    html_resp = client.post("/api/report/html", json=sample_payload)
    assert html_resp.status_code == 200
    assert "<!DOCTYPE html>" in html_resp.text

    # Unknown ticker triggers 400 Bad Request
    bad_ticker = {
        "name": "Bad Ticker",
        "aum_vnd": 10_000_000_000.0,
        "holdings": [{"ticker": "NO_SUCH_TICKER", "weight": 1.0}],
    }
    assert client.post("/api/audit", json=bad_ticker).status_code == 400

    # Invalid portfolio weight sum triggers 422 Validation Error
    bad_weights = {
        "name": "Bad Weights",
        "aum_vnd": 10_000_000_000.0,
        "holdings": [{"ticker": "FPT", "weight": 0.4}, {"ticker": "VCB", "weight": 0.4}],
    }
    assert client.post("/api/audit", json=bad_weights).status_code == 422


def test_cli_sample_case_and_custom_audit(tmp_path: Path) -> None:
    sample_dir = tmp_path / "sample_out"
    rc = cli_main(["sample-case", "--out-dir", str(sample_dir)])
    assert rc == 0
    for filename in ("audit.json", "audit.md", "audit.html"):
        assert (sample_dir / filename).is_file()

    parsed = json.loads((sample_dir / "audit.json").read_text(encoding="utf-8"))
    assert parsed["portfolio"]["name"] == "VN30 Post-FTSE Core Portfolio"
    assert parsed["liquidity"]["liquidity_grade"] in {"A", "B", "C", "D"}

    # Custom portfolio JSON execution + error paths
    custom_json = tmp_path / "custom.json"
    custom_json.write_text(
        json.dumps(
            {
                "name": "Custom Test Fund",
                "aum_vnd": 25_000_000_000.0,
                "holdings": [{"ticker": "FPT", "weight": 0.5}, {"ticker": "HPG", "weight": 0.5}],
                "num_trials": 5,
            }
        ),
        encoding="utf-8",
    )
    custom_dir = tmp_path / "custom_out"
    assert cli_main(["audit", "--portfolio", str(custom_json), "--out-dir", str(custom_dir)]) == 0
    assert (custom_dir / "audit.html").is_file()

    missing_rc = cli_main(["audit", "--portfolio", str(tmp_path / "nope.json"), "--out-dir", str(custom_dir)])
    assert missing_rc == 2


def test_cli_source_override_and_example_portfolios(tmp_path: Path, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    import builtins

    example_path = Path(__file__).resolve().parents[1] / "examples" / "retail_concentrated_portfolio.json"
    out_dir = tmp_path / "example_out"
    assert (
        cli_main(
            [
                "audit",
                "--portfolio",
                str(example_path),
                "--source",
                "offline",
                "--out-dir",
                str(out_dir),
            ]
        )
        == 0
    )
    assert (out_dir / "audit.json").is_file()

    # Forcing live source without vnstock must return clean non-zero exit code without traceback crash
    real_import = builtins.__import__

    def fake_import(name, *args, **kwargs):  # type: ignore[no-untyped-def]
        if name == "vnstock" or name.startswith("vnstock."):
            raise ImportError("No module named 'vnstock'")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", fake_import)
    rc_live_missing = cli_main(
        ["sample-case", "--source", "vnstock", "--out-dir", str(tmp_path / "live_missing")]
    )
    assert rc_live_missing == 1


def test_api_compare_and_compare_html_endpoints() -> None:
    retail_payload = json.loads(
        (Path(__file__).resolve().parents[1] / "examples" / "retail_concentrated_portfolio.json").read_text(
            encoding="utf-8"
        )
    )
    comp_resp = client.post(
        "/api/compare",
        json={"baseline": retail_payload, "auto_ftse_rebalance": True},
    )
    assert comp_resp.status_code == 200
    body = comp_resp.json()
    json.dumps(body, allow_nan=False)
    assert body["baseline"]["liquidity"]["ftse_investable_weight_pct"] == 60.0
    assert body["candidate"]["liquidity"]["ftse_investable_weight_pct"] == 100.0
    assert body["deltas"]["delta_ftse_investable_weight_pct"] == 40.0

    xss_baseline = {**retail_payload, "name": "Retail <script>alert(1)</script>"}
    html_resp = client.post(
        "/api/compare/html",
        json={"baseline": xss_baseline, "auto_ftse_rebalance": True},
    )
    assert html_resp.status_code == 200
    assert "<!DOCTYPE html>" in html_resp.text
    assert "<script>alert(1)</script>" not in html_resp.text
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html_resp.text


def test_cli_import_csv_and_compare_commands(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    csv_path = root / "examples" / "client_holdings_sample.csv"
    csv_out = tmp_path / "csv_out"
    assert (
        cli_main(
            [
                "import-csv",
                "--csv",
                str(csv_path),
                "--name",
                "CSV Client Mandate",
                "--num-trials",
                "250",
                "--turnover",
                "6.0",
                "--out-dir",
                str(csv_out),
            ]
        )
        == 0
    )
    for fn in ("audit.json", "audit.md", "audit.html"):
        assert (csv_out / fn).is_file()
    parsed = json.loads((csv_out / "audit.json").read_text(encoding="utf-8"))
    assert parsed["portfolio"]["name"] == "CSV Client Mandate"
    assert parsed["portfolio"]["aum_vnd"] == 50_000_000_000.0

    # Compare CLI auto-ftse on retail example
    comp_out = tmp_path / "comp_out"
    assert (
        cli_main(
            [
                "compare",
                "--baseline",
                str(root / "examples" / "retail_concentrated_portfolio.json"),
                "--auto-ftse",
                "--out-dir",
                str(comp_out),
            ]
        )
        == 0
    )
    for fn in ("comparison.json", "comparison.md", "comparison.html"):
        assert (comp_out / fn).is_file()
    comp_json = json.loads((comp_out / "comparison.json").read_text(encoding="utf-8"))
    assert comp_json["candidate"]["liquidity"]["ftse_investable_weight_pct"] == 100.0


def test_cli_build_showcase_generates_static_site(tmp_path: Path) -> None:
    site_dir = tmp_path / "site"
    rc = cli_main(["build-showcase", "--out-dir", str(site_dir)])
    assert rc == 0

    index_html = site_dir / "index.html"
    assert index_html.is_file()
    assert "<!DOCTYPE html>" in index_html.read_text(encoding="utf-8")

    expected_html = (
        site_dir / "demo" / "core-audit.html",
        site_dir / "demo" / "retail-audit.html",
        site_dir / "demo" / "ftse-comparison.html",
    )
    for html_file in expected_html:
        assert html_file.is_file()
        assert "<!DOCTYPE html>" in html_file.read_text(encoding="utf-8")

    for json_file in (site_dir / "demo" / "core-audit.json", site_dir / "demo" / "ftse-comparison.json"):
        assert json_file.is_file()
        parsed = json.loads(json_file.read_text(encoding="utf-8"))
        json.dumps(parsed, allow_nan=False)


def test_cli_deliver_and_weekly_pulse_and_self_serve_showcase(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    csv_path = root / "examples" / "client_holdings_sample.csv"

    deliver_dir = tmp_path / "deliver_pack"
    rc_del = cli_main(
        [
            "deliver",
            "--client",
            "Alpha <script>x</script>",
            "--csv",
            str(csv_path),
            "--num-trials",
            "250",
            "--turnover",
            "6.0",
            "--out-dir",
            str(deliver_dir),
        ]
    )
    assert rc_del == 0
    for fn in (
        "01-risk-audit.html",
        "02-before-after-ftse.html",
        "03-executive-brief-vi-en.md",
        "04-sow-contract-draft.md",
        "05-raw-audit.json",
        "06-raw-comparison.json",
    ):
        assert (deliver_dir / fn).is_file()

    weekly_dir = tmp_path / "weekly_docs"
    assert cli_main(["weekly-pulse", "--out-dir", str(weekly_dir)]) == 0
    assert (weekly_dir / "weekly" / "latest-post.md").is_file()
    assert (weekly_dir / "demo" / "weekly-pulse.html").is_file()

    site_dir = tmp_path / "self_serve_site"
    assert cli_main(["build-showcase", "--out-dir", str(site_dir)]) == 0
    assert (site_dir / "demo" / "universe-engine-data.json").is_file()
    assert (site_dir / "demo" / "weekly-pulse.html").is_file()
    assert (site_dir / "weekly" / "latest-post.md").is_file()

    eng_json = json.loads((site_dir / "demo" / "universe-engine-data.json").read_text(encoding="utf-8"))
    json.dumps(eng_json, allow_nan=False)
    assert len(eng_json["universe"]) == 16
    assert len(eng_json["dates"]) > 700

    idx_text = (site_dir / "index.html").read_text(encoding="utf-8")
    for marker in ("csv-dropzone", "btn-run-self", "btn-compare-self", "@media print"):
        assert marker in idx_text
