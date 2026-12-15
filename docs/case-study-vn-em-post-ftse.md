# Case Study: Quantifying Liquidity Cliff, FTSE EM Readiness & Overfit Risk in Vietnam Equities (Post-2026 Regime)

All figures below were generated deterministically using `vn-risk-pulse` (`seed=20260921`, `756` business-day window ending `2026-12-15`, risk-free rate `4.50%` p.a., `10%` max ADV daily participation cap, `2.5x` HOSE ±7% limit-down liquidity stress multiplier).

## 1. Benchmark Comparison Matrix

| Metric | VN30 Post-FTSE Core (`10B VND`) | FTSE EM Mega-Block (`500B VND`) | Retail Concentrated Speculative (`50B VND`) |
| --- | ---: | ---: | ---: |
| Holdings / Trials (`N`) | 8 stocks / 12 trials | 7 stocks / 8 trials | 4 stocks / 250 trials |
| Round-Trip TC / Turnover | 40 bps / 1.5x | 30 bps / 1.0x | 50 bps / 6.0x |
| **Validation Verdict** | **FAIL** | **FAIL** | **FAIL** |
| **Liquidity Grade** | **A** | **C** | **B** |
| **FTSE EM Investable Share** | **100.0%** | **100.0%** | **60.0%** |
| Gross Annualized Return | **+20.39%** | **+20.02%** | **+5.35%** |
| Annualized Volatility / Beta | 16.74% / 1.05 | 17.29% / 1.07 | 21.38% / 1.15 |
| Gross Sharpe / Net Sharpe @ Base TC | 0.924 / **0.888** | 0.882 / **0.865** | 0.140 / **-0.000** |
| Total Est. Annual Cost Drag (incl. Impact) | **72.2 bps** | **90.8 bps** | **520.6 bps** |
| Net Annual Return @ Base TC | **+19.79%** | **+19.72%** | **+2.35%** |
| PSR / **DSR** | 0.945 / **0.473** | 0.937 / **0.527** | 0.596 / **0.005** |
| Min Track Record Length (`MinTRL`) | 3.18 yrs | 3.48 yrs | **137.61 yrs** |
| Max Drawdown (Underwater Streak) | -17.97% (269d) | -18.16% (269d) | **-26.27%** (276d) |
| Hist VaR 95% / CVaR 95% (1-day) | 1.53% / 2.29% | 1.62% / 2.36% | 2.16% / 2.87% |
| Weighted DTL (Normal / HOSE -7%) | 0.03d / 0.07d | 1.53d / **3.83d** | 0.46d / 1.16d |
| Worst-Position DTL (HOSE Stress) | 0.11d | **6.05d** | 2.63d |
| 1-Day / 5-Day Liquidation Capacity | 100.0% / 100.0% | **69.4%** / 100.0% | 99.0% / 100.0% |
| Effective N (`1 / HHI`) | **7.58** | **6.39** | **3.77** |
| 2022 Bond & Margin Crunch Shock | -25.14% (-2.51B) | -26.24% (-131.20B) | **-29.65%** (-14.82B) |
| Foreign EM Outflow Shock | -14.30% (-1.43B) | -14.31% (-71.55B) | -14.00% (-7.00B) |
| Systemic Tail Crash (3x -7% Floors) | -21.00% (0.17d exit) | -21.00% (**9.07d exit**) | -21.00% (3.95d exit) |

## 2. Four Institutional Findings

### Finding 1: AUM Scale Turns a Grade-A Basket into a Grade-C Execution Risk
At `10B VND`, the VN30 Post-FTSE Core exits 100% in 1 day (`0.07d` stress DTL, **Grade A**). Scaling a nearly identical FTSE blue-chip allocation to `500B VND` drops 1-day exit capacity to **69.4%**, stretches weighted HOSE stress DTL to **3.83 days**, pushes the slowest constituent to **6.05 days**, and delays systemic tail-crash exit to **9.07 trading days** (**Grade C**).

### Finding 2: Hidden FTSE EM Investability Bottlenecks (`60%` vs `100%`)
Even among VN30 names, allocation choices create structural foreign-flow blockers:
- Full foreign-ownership limits (`TCB` with `0.0%` remaining FOL room) and low state free-float (`GAS` at `4.2%` vs the `>= 15%` FTSE threshold) reduce FTSE EM eligibility of the Retail Speculative basket to **60.0%**.
- Both Core and 500B Mandates achieve **100.0% FTSE EM Investable Weight**.

### Finding 3: Turnover & Cost Drag Completely Erase Gross Alpha
For the Retail Concentrated portfolio (`VHM 35%`, `VND 25%`, `TCB 20%`, `GAS 20%`), a **6.0x** annual turnover at `50 bps` round-trip plus market impact generates **520.6 bps/year** total cost drag — shrinking `+5.35%` gross return down to `+2.35%` net (**0.000 Net Sharpe**). Under the 2022 Bond & Margin Crunch stress test, losses hit **-29.65%** (**14.82B VND**).

### Finding 4: Deflated Sharpe Ratio Catches False Positives Even at `+20.39%` Return
Notice that both `VN30 Core` (`+20.39%` gross return, `0.924` Sharpe, `PSR = 0.945`) and `FTSE 500B` (`+20.02%`, `0.882` Sharpe) receive a **`FAIL` gate verdict** on a 3-year window because `MinTRL` exceeds the 3.00-year sample (`3.18` and `3.48` years respectively) and accounting for `8–12` tested variants yields **DSR = 0.473–0.527** (< `0.95` gate). Meanwhile, searching `250` backtest variants collapses Retail DSR to **0.005** (`MinTRL = 137.61 years`).

## 3. Reproducing Locally

```bash
source .venv/bin/activate
vn-risk-pulse sample-case --out-dir out/sample-case
```

Or launch the interactive web cockpit (`vn-risk-pulse serve`) and switch presets between **VN30 Post-FTSE Institutional Core**, **Retail Concentrated High-Beta Overfit**, and **FTSE Mega-Block Institutional Fund**.
