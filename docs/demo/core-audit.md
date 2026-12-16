# VN EM Risk Pulse Audit: VN30 Post-FTSE Core Portfolio

- **Generated:** `2026-12-16T14:40:35+00:00` | **Source:** `offline` | **Window:** `2024-01-23` -> `2026-12-15` (755 trading days)
- **AUM:** 10.00B VND | **Benchmark:** `VNINDEX` | **Validation Verdict:** **FAIL** | **Liquidity Grade:** **A**

## 1. Executive Scorecard

| Metric | Value | Benchmark / Gate Context |
| --- | ---: | --- |
| Annualized Return (Gross) | 20.39% | Turnover 1.5x/yr |
| Annualized Volatility | 16.74% | Beta vs VNINDEX: 1.05 |
| Gross Sharpe / Sortino | 0.92 / 1.37 | Rf = 4.50% |
| Net Annual Return @ 40 bps | 19.79% | Net Sharpe: 0.89 |
| Max Drawdown (Duration) | -17.97% (269d) | Calmar proxy: 1.13 |
| Hist VaR 95% / CVaR 95% (1d) | 1.53% / 2.29% | Cornish-Fisher 95%: 1.59% |
| Deflated Sharpe Ratio (DSR) | 0.473 | 12 trials (PSR: 0.945, MinTRL: 3.18 yrs) |
| FTSE EM Investable Share | 100.0% | 5d Stress Exit: 100.0% |
| Weighted DTL (Normal / HOSE -7%) | 0.03d / 0.07d | Cap: 10% ADV |
| Concentration (HHI / Effective N) | 0.132 / 7.58 | 8 holdings |

## 2. Position Microstructure & FTSE EM Readiness

| Ticker | Sector | Weight | Value | ADV | DTL Normal | DTL Stress | Impact (bps) | FOL Left | FTSE Ready |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| FPT | Technology | 18.0% | 1.80B VND | 620.00B VND | 0.03d | 0.07d | 3.5 | 0.8% | YES |
| HPG | Materials | 16.0% | 1.60B VND | 820.00B VND | 0.02d | 0.05d | 3.9 | 25.4% | YES |
| VCB | Banking | 14.0% | 1.40B VND | 310.00B VND | 0.05d | 0.11d | 4.5 | 6.5% | YES |
| SSI | Financials | 12.0% | 1.20B VND | 710.00B VND | 0.02d | 0.04d | 4.1 | 55.0% | YES |
| MWG | Consumer Discretionary | 10.0% | 1.00B VND | 430.00B VND | 0.02d | 0.06d | 4.9 | 2.1% | YES |
| VHM | Real Estate | 10.0% | 1.00B VND | 460.00B VND | 0.02d | 0.05d | 4.5 | 34.0% | YES |
| VNM | Consumer Staples | 10.0% | 1.00B VND | 260.00B VND | 0.04d | 0.10d | 3.1 | 48.0% | YES |
| CTG | Banking | 10.0% | 1.00B VND | 240.00B VND | 0.04d | 0.10d | 4.7 | 3.2% | YES |

## 3. Transaction Cost Sensitivity Matrix

| Round-Trip TC (bps) | Annual Drag | Net Annual Return | Net Sharpe |
| ---: | ---: | ---: | ---: |
| 0 | 0.00% | 20.39% | 0.92 |
| 20 | 0.30% | 20.09% | 0.91 |
| 40 | 0.60% | 19.79% | 0.89 |
| 60 | 0.90% | 19.49% | 0.87 |
| 100 | 1.50% | 18.89% | 0.83 |

## 4. Vietnam Macro & HOSE Microstructure Stress Tests

| Scenario | Portfolio Shock | Loss (VND) | Stressed AUM | Worst Holding | Stress Exit |
| --- | ---: | ---: | ---: | --- | ---: |
| 2022 Bond & Margin Liquidity Crunch | -25.14% | 2.51B VND | 7.49B VND | VHM (-38.0%) | 0.07d |
| Foreign EM Rebalance / Passive Fund Outflow | -14.30% | 1.43B VND | 8.57B VND | SSI (-18.0%) | 0.05d |
| VND Depreciation & Rate Hike Shock | -12.84% | 1.28B VND | 8.72B VND | VHM (-22.0%) | 0.06d |
| Correlation-to-1 Systemic Tail Crash (3x HOSE -7% Floors) | -21.00% | 2.10B VND | 7.90B VND | FPT (-21.0%) | 0.17d |

## 5. Risk Warnings
- **WARNING:** Anti-overfit validation gate FAILED (DSR = 0.473, Net Sharpe @ 40 bps = 0.89).
- **WARNING:** Severe drawdown vulnerability in '2022 Bond & Margin Liquidity Crunch': -25.1% (2.51B VND).

## 6. Actionable Recommendations
- Reduce strategy trial overfitting (currently 12 trials), lower turnover from 1.5x, or collect longer live out-of-sample evidence.
- Introduce VN30 futures dynamic beta hedging or defensive cash buffer to cap stress loss within -20%.

---
*Disclaimer: Quantitative risk diagnostic tooling for institutional/research decision support only; not licensed investment advice.*
