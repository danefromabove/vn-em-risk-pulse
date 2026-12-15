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
