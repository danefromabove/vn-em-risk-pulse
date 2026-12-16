# Hi, I'm `[Họ tên]` (`danefromabove`)

**Quantitative Risk & Financial Data Systems Engineer** | Vietnam Post-FTSE Emerging Market Infrastructure & Global Remote Quant Engineering

Building production-grade tail-risk diagnostics, exchange microstructure liquidity models, and anti-overfitting statistical validation pipelines for frontier-to-emerging equity markets.

---

### Flagship Live Self-Serve App & Case Study

- **Repo:** [`danefromabove/vn-em-risk-pulse`](https://github.com/danefromabove/vn-em-risk-pulse)
- **Live Zero-Server CSV Checker & Weekly Pulse:** [https://danefromabove.github.io/vn-em-risk-pulse/](https://danefromabove.github.io/vn-em-risk-pulse/) *(drag & drop any portfolio CSV, run Before-vs-After FTSE comparison in-browser, or export A4 PDF)*

**Verified Post-FTSE Benchmark Highlights (`756`-day deterministic VN30 regime, `seed=20260921`):**
- **Scale & Microstructure Liquidity:** Scaling a 100% FTSE-ready VN30 basket from `10B VND` (**Grade A**, `0.07d` stress exit, `+20.39%` gross / `+19.79%` net, Net Sharpe `0.888`) to `500B VND` cuts 1-day exit capacity to `69.4%` and stretches worst-name HOSE ±7% stress exit to **`6.05d`** (`9.07d` under 3 consecutive limit-downs — **Grade C**).
- **Hidden Cost Drag & FTSE Bottlenecks:** Automated rebalancing of a `50B VND` concentrated speculative basket shifts FTSE EM investability **`60.0% -> 100.0%`**, trims total annual cost drag **`520.6 bps -> 111.6 bps`**, lifts Net Sharpe **`-0.00 -> 0.47`**, and cuts modeled 2022 Bond & Margin Crunch drawdown loss **`14.82B -> 13.68B VND`**.
- **Anti-Overfitting Gate:** Bailey & López de Prado daily-frequency PSR / DSR / MinTRL catches false-positive backtest inflation (`DSR = 0.473` across 12 trials over 3 years even at `+20.39%` return; `DSR = 0.005` across 250 trials).
- **Compliance-First Architecture:** Built cleanly for **Decree 363/2026/NĐ-CP** (`--source csv --prices-dir` offline BYOD broker feeds + Vnstock Gen 5/6 `Market` adapter) and **Decree 13/PDPL** (zero investor PII).

---

### Core Engineering Stack

- **Quantitative & Statistical Systems:** `Python 3.11–3.13`, `NumPy`, `Pandas`, `SciPy`, `Pydantic v2` (`allow_nan=False` finite-JSON invariants), PSR/DSR/MinTRL validation gates, Cornish-Fisher tail guards.
- **APIs, UI & Delivery:** `FastAPI`, `Uvicorn`, zero-CDN SVG web cockpits, XSS-safe standalone HTML5 B2B reporting, `Docker` (non-root), `Pytest` TDD, `GitHub Actions` CI/Pages.
- **Vietnam Quantitative Ecosystem:** `vn-em-risk-pulse` (commercial risk/audit layer), paired with internal research & factor-validation stacks (`quant-vn`, `quant-vn-prod-repo`, `fiinquant-terminal`, `Quant-vietnam`).

---

### Work With Me (Global Remote & Vietnam B2B Tier-1 Diagnostics)

1. **Global Remote Roles:** Quantitative Risk Engineer · Quant Data Engineer · Systematic Backtest Validation & Risk Infrastructure Engineer.
2. **B2B Software Engineering Sprints:** 5-day Portfolio Liquidity, Tail-Risk & DSR Diagnostic Tooling (`CSV`/`JSON` → `HTML` Board Pack; strictly software engineering & risk analytics — non-advisory under Law on Securities `54/2019/QH14`).

- **GitHub:** [@danefromabove](https://github.com/danefromabove)
- **Live Showcase:** [https://danefromabove.github.io/vn-em-risk-pulse/](https://danefromabove.github.io/vn-em-risk-pulse/)
- **LinkedIn:** `[LinkedIn URL]` · **Email:** `[Email]`
