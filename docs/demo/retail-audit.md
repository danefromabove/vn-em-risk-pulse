# VN EM Risk Pulse Audit: Retail Concentrated Speculative Portfolio

- **Generated:** `2026-12-15T04:00:11+00:00` | **Source:** `offline` | **Window:** `2024-01-23` -> `2026-12-15` (755 trading days)
- **AUM:** 50.00B VND | **Benchmark:** `VNINDEX` | **Validation Verdict:** **FAIL** | **Liquidity Grade:** **B**

## 1. Executive Scorecard

| Metric | Value | Benchmark / Gate Context |
| --- | ---: | --- |
| Annualized Return (Gross) | 5.35% | Turnover 6.0x/yr |
| Annualized Volatility | 21.38% | Beta vs VNINDEX: 1.15 |
| Gross Sharpe / Sortino | 0.14 / 0.20 | Rf = 4.50% |
| Net Annual Return @ 50 bps | 2.35% | Net Sharpe: -0.00 |
| Max Drawdown (Duration) | -26.27% (276d) | Calmar proxy: 0.20 |
| Hist VaR 95% / CVaR 95% (1d) | 2.16% / 2.87% | Cornish-Fisher 95%: 2.15% |
| Deflated Sharpe Ratio (DSR) | 0.005 | 250 trials (PSR: 0.596, MinTRL: 137.61 yrs) |
| FTSE EM Investable Share | 60.0% | 5d Stress Exit: 100.0% |
| Weighted DTL (Normal / HOSE -7%) | 0.46d / 1.16d | Cap: 10% ADV |
| Concentration (HHI / Effective N) | 0.265 / 3.77 | 4 holdings |

## 2. Position Microstructure & FTSE EM Readiness

| Ticker | Sector | Weight | Value | ADV | DTL Normal | DTL Stress | Impact (bps) | FOL Left | FTSE Ready |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| VHM | Real Estate | 35.0% | 17.50B VND | 460.00B VND | 0.38d | 0.95d | 18.7 | 34.0% | YES |
| VND | Financials | 25.0% | 12.50B VND | 390.00B VND | 0.32d | 0.80d | 23.4 | 82.0% | YES |
| TCB | Banking | 20.0% | 10.00B VND | 510.00B VND | 0.20d | 0.49d | 11.1 | 0.0% | NO |
| GAS | Utilities | 20.0% | 10.00B VND | 95.00B VND | 1.05d | 2.63d | 18.8 | 46.8% | NO |

## 3. Transaction Cost Sensitivity Matrix

| Round-Trip TC (bps) | Annual Drag | Net Annual Return | Net Sharpe |
| ---: | ---: | ---: | ---: |
| 0 | 0.00% | 5.35% | 0.14 |
| 20 | 1.20% | 4.15% | 0.08 |
| 40 | 2.40% | 2.95% | 0.03 |
| 60 | 3.60% | 1.75% | -0.03 |
| 100 | 6.00% | -0.65% | -0.14 |

## 4. Vietnam Macro & HOSE Microstructure Stress Tests

| Scenario | Portfolio Shock | Loss (VND) | Stressed AUM | Worst Holding | Stress Exit |
| --- | ---: | ---: | ---: | --- | ---: |
| 2022 Bond & Margin Liquidity Crunch | -29.65% | 14.82B VND | 35.17B VND | VHM (-38.0%) | 1.16d |
| Foreign EM Rebalance / Passive Fund Outflow | -14.00% | 7.00B VND | 43.00B VND | VND (-18.0%) | 0.87d |
| VND Depreciation & Rate Hike Shock | -16.20% | 8.10B VND | 41.90B VND | VHM (-22.0%) | 0.98d |
| Correlation-to-1 Systemic Tail Crash (3x HOSE -7% Floors) | -21.00% | 10.50B VND | 39.50B VND | VHM (-21.0%) | 3.95d |

## 5. Risk Warnings
- **WARNING:** Single-stock concentration alert: VHM is 35.0% of AUM (Effective N = 3.77).
- **WARNING:** Only 60.0% of AUM qualifies as FTSE EM investable (blocked/constrained: TCB, GAS).
- **WARNING:** Anti-overfit validation gate FAILED (DSR = 0.005, Net Sharpe @ 50 bps = -0.00).
- **WARNING:** Severe drawdown vulnerability in '2022 Bond & Margin Liquidity Crunch': -29.6% (14.82B VND).

## 6. Actionable Recommendations
- Cap single-name exposure on VHM below 20% to bring Effective N >= 5.0 and dampen idiosyncratic HOSE limit-down risk.
- Rotate FTSE-blocked names (TCB, GAS) into open-room, >=15% free-float FTSE Secondary EM candidates if targeting foreign passive inflows.
- Reduce strategy trial overfitting (currently 250 trials), lower turnover from 6.0x, or collect longer live out-of-sample evidence.
- Introduce VN30 futures dynamic beta hedging or defensive cash buffer to cap stress loss within -20%.

---
*Disclaimer: Quantitative risk diagnostic tooling for institutional/research decision support only; not licensed investment advice.*
