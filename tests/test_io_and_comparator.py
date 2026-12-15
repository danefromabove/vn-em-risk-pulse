"""Tests for CSV portfolio importer, FTSE rebalance advisor, and before/after comparator."""

import json
from pathlib import Path

import pytest

from vn_em_risk_pulse.comparator import compare_portfolios, suggest_ftse_rebalance
from vn_em_risk_pulse.io_utils import load_portfolio_file, load_portfolio_from_csv
from vn_em_risk_pulse.models import Holding, PortfolioInput
from vn_em_risk_pulse.reporter import render_comparison_html, render_comparison_markdown


def test_load_portfolio_from_csv_supports_value_vnd_and_weights(tmp_path: Path) -> None:
    val_csv = tmp_path / "client_values.csv"
    val_csv.write_text(
        "ticker,value_vnd\n"
        " vhm ,17500000000\n"
        "VND,12500000000\n"
        "tcb,10000000000\n"
        "GAS,10000000000\n",
        encoding="utf-8",
    )
    p_val = load_portfolio_from_csv(val_csv, name="Client Alpha")
    assert p_val.name == "Client Alpha"
    assert p_val.aum_vnd == pytest.approx(50_000_000_000.0)
    wmap = p_val.weight_map()
    assert wmap["VHM"] == pytest.approx(0.35)
    assert wmap["GAS"] == pytest.approx(0.20)
    assert sum(wmap.values()) == pytest.approx(1.0)

    # Decimal weights
    dec_csv = tmp_path / "weights_dec.csv"
    dec_csv.write_text("ticker,weight\nFPT,0.4\nVCB,0.6\n", encoding="utf-8")
    p_dec = load_portfolio_file(dec_csv)
    assert p_dec.weight_map() == pytest.approx({"FPT": 0.4, "VCB": 0.6})

    # Percentage weights (sum ~ 100)
    pct_csv = tmp_path / "weights_pct.csv"
    pct_csv.write_text("ticker,weight\nFPT,40\nHPG,35\nVCB,25\n", encoding="utf-8")
    p_pct = load_portfolio_from_csv(pct_csv)
    assert p_pct.weight_map() == pytest.approx({"FPT": 0.4, "HPG": 0.35, "VCB": 0.25})


def test_load_portfolio_from_csv_rejects_invalid_inputs(tmp_path: Path) -> None:
    dup_csv = tmp_path / "dup.csv"
    dup_csv.write_text("ticker,value_vnd\nFPT,100\nfpt,200\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Duplicate"):
        load_portfolio_from_csv(dup_csv)

    neg_csv = tmp_path / "neg.csv"
    neg_csv.write_text("ticker,value_vnd\nFPT,-100\nVCB,200\n", encoding="utf-8")
    with pytest.raises(ValueError, match="positive"):
        load_portfolio_from_csv(neg_csv)

    bad_cols = tmp_path / "bad_cols.csv"
    bad_cols.write_text("symbol,shares\nFPT,1000\n", encoding="utf-8")
    with pytest.raises(ValueError, match="ticker"):
        load_portfolio_from_csv(bad_cols)

    bad_sum = tmp_path / "bad_sum.csv"
    bad_sum.write_text("ticker,weight\nFPT,0.4\nVCB,0.4\n", encoding="utf-8")
    with pytest.raises(ValueError, match="sum"):
        load_portfolio_from_csv(bad_sum)


def test_suggest_ftse_rebalance_and_compare_portfolios_with_xss_safe_reports() -> None:
    xss_name = "Retail Client <script>alert('xss')</script>"
    baseline = PortfolioInput(
        name=xss_name,
        aum_vnd=50_000_000_000.0,
        holdings=[
            Holding(ticker="VHM", weight=0.35),
            Holding(ticker="VND", weight=0.25),
            Holding(ticker="TCB", weight=0.20),
            Holding(ticker="GAS", weight=0.20),
        ],
        num_trials=250,
        tc_bps_round_trip=50.0,
        annualized_turnover=6.0,
    )

    candidate = suggest_ftse_rebalance(
        baseline, max_single_weight=0.20, min_effective_n=5.0, max_turnover=1.5
    )
    cand_weights = list(candidate.weight_map().values())
    assert sum(cand_weights) == pytest.approx(1.0)
    assert max(cand_weights) <= 0.20 + 1e-6
    assert 1.0 / sum(w ** 2 for w in cand_weights) >= 5.0
    assert candidate.annualized_turnover <= 1.5
    assert candidate.num_trials == 250  # preserves trial count honestly

    comp = compare_portfolios(baseline, candidate)
    serialized = json.dumps(comp.model_dump(mode="json"), allow_nan=False)
    assert "VHM" in serialized
    assert comp.baseline.liquidity.ftse_investable_weight_pct == pytest.approx(60.0)
    assert comp.candidate.liquidity.ftse_investable_weight_pct == pytest.approx(100.0)
    assert comp.deltas.delta_ftse_investable_weight_pct > 0.0
    assert comp.deltas.delta_annual_cost_drag_bps < 0.0
    assert comp.deltas.delta_bond_crunch_loss_vnd < 0.0

    md = render_comparison_markdown(comp)
    html_out = render_comparison_html(comp)
    assert "Before vs. After" in md
    assert "<script>alert('xss')</script>" not in html_out
    assert "&lt;script&gt;alert(&#x27;xss&#x27;)&lt;/script&gt;" in html_out
