# Design Document: VN EM Risk Pulse (`vn-em-risk-pulse`)

Date: 2026-12-15
Author: danefromabove
Status: Approved for Implementation

## 1. Strategic Context & Differentiation

This repository is the commercial Proof-of-Work and B2B Audit Engine complementing existing internal Vietnam quant research stacks (`quant-vn`, `quant-vn-prod-repo`, `fiinquant-terminal`, `Quant-vietnam`).
Rather than duplicating alpha research scripts, `vn-em-risk-pulse` packages institutional risk auditing into an externally presentable product targeting post-FTSE Secondary Emerging Market capital flows (2026-2030), Vietnam International Financial Center (VIFC) risk teams, asset managers, securities firms, and high-net-worth portfolios.

Core value propositions:
1. **HOSE Microstructure Liquidity Modeling:** Days-to-Liquidate (DTL) under normal participation caps and a ±7% floor-limit liquidity freeze stress (2.5x normal exit horizon / 60% ADV evaporation), plus square-root market impact and FTSE EM investability readiness (ADV >= 20B VND, free-float >= 15%, open foreign room).
2. **Tail-Risk & Concentration Audit:** Historical VaR/CVaR (95%, 99%), Cornish-Fisher VaR with monotonicity protection against extreme-skew/kurtosis tail inversion, drawdown duration, tracking error, information ratio, HHI, and effective N.
3. **Anti-Overfit Statistical Gate:** Bailey & López de Prado Probabilistic Sharpe Ratio (PSR), Deflated Sharpe Ratio (DSR) correcting for multiple-testing trials `num_trials`, Minimum Track Record Length (`MinTRL`), and net-of-cost Transaction Cost sensitivity across `[0, 20, 40, 60, 100]` bps round-trip including VN 0.10% sell tax.
4. **Vietnam Macro & Microstructure Stress Suite:** Deterministic scenario shocks covering 2022 Bond/Margin Liquidity Crunch, Foreign EM Rebalance Outflow, VND Depreciation & Rate Hike, and Correlation-to-1 Systemic Tail Crash (~3 consecutive HOSE -7% floors).
5. **Dual Delivery Surface:** CLI (`vn-risk-pulse`), self-contained Markdown/HTML audit packs, and FastAPI + 1-page interactive dashboard.

## 2. Architecture (`src/vn_em_risk_pulse/`)

```
models.py            -> Pydantic v2 request/response schemas & finite-number validators
data_provider.py     -> OfflineVNDataProvider (16 VN30 stocks, 756d deterministic), VnstockDataProvider
risk_engine.py       -> Returns, Sharpe/Sortino, VaR/CVaR, Cornish-Fisher, Drawdown, Beta/IR, HHI
liquidity_engine.py  -> Normal/HOSE-stress DTL, sqrt impact, VN sell tax + brokerage drag, FTSE EM readiness
validation_engine.py -> Daily-frequency PSR/DSR/MinTRL, TC sensitivity grid, PASS/WARN/FAIL verdict
stress_engine.py     -> 4 Vietnam market/macro stress scenarios
auditor.py           -> Orchestrator combining engines + deterministic recommendations/warnings
reporter.py          -> Markdown and XSS-safe HTML executive report generators
cli.py               -> sample-case, audit, serve subcommands
api.py               -> FastAPI JSON API & static dashboard routes
static/index.html    -> Interactive single-page dashboard (zero build step)
```

## 3. Non-Functional Invariants

- **Zero `NaN`/`Inf` Leakage:** All JSON outputs strictly conform to RFC 8259 (`allow_nan=False`). Flat zero-volatility series or zero-ADV holdings degrade deterministically without `ZeroDivisionError` or `NaN`.
- **Frequency Consistency in DSR:** `PSR`, `DSR`, and `MinTRL` operate strictly in daily Sharpe units so `V[SR_hat]` scaling (`1/(n-1)`) matches `SR0`, guaranteeing `DSR` monotonically decreases as `num_trials` increases. Display metrics (`sharpe_ratio`, `net_sharpe`) annualize via `sqrt(252)`.
- **XSS Safety:** All user-supplied strings (`portfolio.name`, tickers) are escaped with `html.escape` before embedding in HTML reports.
- **No Unaudited Advisory Claims:** Software outputs are strictly quantitative diagnostic tooling, not licensed investment advice or broker-dealer execution.
