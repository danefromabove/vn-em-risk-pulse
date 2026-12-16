# VN EM Risk Pulse (`vn-em-risk-pulse`)

[![CI](https://github.com/danefromabove/vn-em-risk-pulse/actions/workflows/ci.yml/badge.svg)](https://github.com/danefromabove/vn-em-risk-pulse/actions/workflows/ci.yml)
[![Live Showcase](https://img.shields.io/badge/Live%20Demo-GitHub%20Pages-0284c7.svg)](https://danefromabove.github.io/vn-em-risk-pulse/)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13-blue.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> **Vietnam Emerging-Market Quant Audit, HOSE Microstructure Liquidity & Deflated Sharpe Gate Engine**

**Live Interactive Report Showcase:** [https://danefromabove.github.io/vn-em-risk-pulse/](https://danefromabove.github.io/vn-em-risk-pulse/)

Built for institutional funds, securities risk desks, and quant researchers preparing Vietnam equity portfolios for the post-FTSE Secondary Emerging Market regime (2026–2030). Complements upstream alpha research stacks with independent risk verification, HOSE ±7% limit-down liquidation modeling, FTSE EM investability checks, and Bailey–López de Prado anti-overfitting gates.

![VN EM Risk Pulse Interactive Cockpit](docs/assets/dashboard-preview.png)

---

## Key Capabilities

- **Tail-Risk & Concentration Engine (`risk_engine.py`):** Annualized return/volatility, Sharpe, Sortino, max drawdown & underwater streak, historical 95%/99% VaR & CVaR, inversion-protected 95% Cornish-Fisher VaR, beta, tracking error, information ratio, HHI, and Effective N. Zero-volatility safe.
- **HOSE Microstructure Liquidity & FTSE EM Readiness (`liquidity_engine.py`):** Normal vs. ±7% limit-down stress Days-to-Liquidate (`2.5x` horizon / `60%` liquidity evaporation), square-root market impact, annualized transaction cost + VN sell-tax drag, `1d` / `5d` liquidation schedules, `A/B/C/D` grading, and FTSE investability screening (`ADV >= 20B VND`, `free float >= 15%`, remaining foreign ownership room `> 0%`). Handles zero-ADV positions cleanly without `ZeroDivisionError`.
- **Anti-Overfit Statistical Validation (`validation_engine.py`):** Daily-frequency Probabilistic Sharpe Ratio (**PSR**), Deflated Sharpe Ratio (**DSR**) penalizing multiple-testing trial count `N`, Minimum Track Record Length (**MinTRL**), transaction cost sensitivity across `[0, 20, 40, 60, 100]` bps round-trip, and automated `PASS / WARN / FAIL` verdicts.
- **Vietnam Macro & Tail Stress Scenarios (`stress_engine.py`):**
  1. `2022_bond_margin_crunch`: Corporate bond & broker margin liquidation crunch
  2. `foreign_em_outflow`: Passive EM rebalance risk-off outflow
  3. `vnd_rate_hike_shock`: VND FX depreciation & SBV rate-hike compression
  4. `hose_limit_down_crash`: Correlation-to-1 systemic tail crash (3 consecutive HOSE -7% floors)
- **Dual Delivery Surface (`cli.py`, `api.py`, `reporter.py`, `static/index.html`):**
  - Strict `allow_nan=False` JSON outputs (`audit.json`), Markdown (`audit.md`), and XSS-escaped standalone HTML5 B2B executive packs (`audit.html`)
  - FastAPI REST service + zero-build interactive web cockpit (`GET /`)

---

## Verified Benchmark Snapshot

From running `vn-risk-pulse` on our deterministic 756-day VN30 dataset (`seed=20260921`, `Rf=4.50%`):

| Portfolio | Verdict | Liq. Grade | FTSE EM Ready | Gross / Net Return | Net Sharpe | DSR (Trials) | Max DD | 2022 Crunch |
| --- | :---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **VN30 Core (10B VND)** | `FAIL` | **A** | **100.0%** | +20.39% / +19.79% | **0.888** | 0.473 (12) | -17.97% | -25.14% |
| **FTSE EM 500B Mandate** | `FAIL` | **C** | **100.0%** | +20.02% / +19.72% | **0.865** | 0.527 (8) | -18.16% | -26.24% |
| **Retail Concentrated (50B)** | `FAIL` | **B** | **60.0%** | +5.35% / +2.35% | **-0.000** | 0.005 (250) | **-26.27%** | **-29.65%** |

Read the full quantitative breakdown in [docs/case-study-vn-em-post-ftse.md](docs/case-study-vn-em-post-ftse.md).

---

## Quickstart

```bash
# 1. Create virtual environment & install package with dev/test tools
uv venv --python 3.13 .venv
uv pip install --python .venv/bin/python -e ".[dev]"

# Optional: add live Vietnam equity feed support via vnstock
# uv pip install --python .venv/bin/python -e ".[dev,live]"

# 2. Run test suite
.venv/bin/pytest -v

# 3. Generate flagship institutional audit bundle (JSON + MD + HTML)
.venv/bin/vn-risk-pulse sample-case --out-dir out/sample-case

# 4. Run audit on included example JSON/CSV files, custom HOSE/HNX metadata, or 1-command Tier-1 client delivery
.venv/bin/vn-risk-pulse import-csv --csv examples/client_holdings_sample.csv --out-dir out/csv-audit
.venv/bin/vn-risk-pulse compare --baseline examples/retail_concentrated_portfolio.json --auto-ftse --out-dir out/comparison
.venv/bin/vn-risk-pulse deliver --client "Client Desk" --csv examples/client_holdings_sample.csv --out-dir out/client-pack
# .venv/bin/vn-risk-pulse import-csv --csv examples/client_holdings_sample.csv --source csv --prices-dir /path/ohlcv --metadata-file examples/custom_metadata_sample.csv --out-dir out/live-csv
# .venv/bin/vn-risk-pulse weekly-pulse --out-dir docs
# .venv/bin/vn-risk-pulse build-showcase --out-dir docs

# 5. Launch FastAPI server & interactive dashboard (http://127.0.0.1:8000)
.venv/bin/vn-risk-pulse serve --host 127.0.0.1 --port 8000

# 6. Or run via Docker (non-root container on port 8000)
# docker build -t vn-em-risk-pulse . && docker run -p 8000:8000 vn-em-risk-pulse
```

---

## REST API Endpoints

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/` | Zero-build interactive quantitative cockpit (`static/index.html`) |
| `GET` | `/api/health` | Service health & package version |
| `GET` | `/api/universe` | 16-stock offline VN30 reference universe + FTSE metadata |
| `GET` | `/api/sample-portfolio` | Default flagship VN30 Post-FTSE Core configuration |
| `POST` | `/api/audit` | Run full quantitative audit returning `AuditReport` JSON |
| `POST` | `/api/report/html` | Generate standalone XSS-safe HTML5 executive report |
| `POST` | `/api/compare` | Compare baseline vs. candidate or auto FTSE-rebalanced portfolio (`ComparisonReport`) |
| `POST` | `/api/compare/html` | Generate standalone XSS-safe HTML5 Before-vs-After comparison report |

---

## Architecture & Documentation

```
src/vn_em_risk_pulse/
├── models.py            # Pydantic v2 schemas & finite-JSON validator
├── io_utils.py          # CSV (`ticker,value_vnd` / `weight`) & JSON client loaders
├── data_provider.py     # Offline VN30 simulator, Decree 363 local CSV loader & Vnstock Gen 5/6 adapter
├── risk_engine.py       # Sharpe/Sortino, VaR/CVaR, Cornish-Fisher, Drawdown, HHI
├── liquidity_engine.py  # HOSE normal/-7% stress DTL, sqrt impact, FTSE EM readiness
├── validation_engine.py # Daily PSR/DSR/MinTRL gate & TC sensitivity grid
├── stress_engine.py     # 4 Vietnam macro/microstructure stress scenarios
├── auditor.py           # End-to-end diagnostic orchestrator & rule alerts
├── comparator.py        # Auto FTSE rebalance advisor & Before-vs-After delta engine
├── reporter.py          # Print-ready (A4 @media print) Markdown & XSS-safe HTML5 renderers
├── deliver.py           # One-command 6-file Tier-1 B2B client delivery & SOW bundle
├── weekly_pulse.py      # Automated weekly diagnostics & bilingual LinkedIn post generator
├── showcase.py          # Zero-server Self-Serve CSV Risk Checker & GitHub Pages builder
├── site_config.py       # Single-source CTA & contact config loader (`config/site.json`)
├── cli.py               # vn-risk-pulse CLI (sample-case, audit, import-csv, compare, deliver, weekly-pulse, build-showcase, serve)
├── api.py               # FastAPI server
└── static/index.html    # Interactive web cockpit
```

- [Live Self-Serve Checker & Showcase](https://danefromabove.github.io/vn-em-risk-pulse/)
- [Centralized Contact & CTA Config](config/site.json) (edit once to update web CTA links site-wide)
- [Design Specification](docs/design/2026-12-15-vn-em-risk-pulse-design.md)
- [Post-FTSE Case Study](docs/case-study-vn-em-post-ftse.md)
- [Data Sources & Decree 363/2026/NĐ-CP Guide](docs/data-sources-and-decree-363.md)
- [B2B Offer Ladder & Regulatory Checklist](docs/b2b-offer-and-legal-checklist.md)
- [Launch & Outreach Kit](docs/launch-and-outreach-kit.md)
- [10 Targeted Outreach Messages & ATS CV Kit](docs/outreach/10-targeted-outreach-and-cv-kit.md)
- [GitHub Profile README Draft (`danefromabove`)](docs/profile/danefromabove-profile-README.md)
- [Tier-1 B2B SOW Legal Template](docs/templates/tier1-audit-sow-template.md)
- [30-Target Outreach CRM CSV](docs/templates/outreach-pipeline-template.csv)
- [GitHub Setup Script (`gh` Topics, About & Pages)](scripts/configure_github_repo.sh)
- [GitHub Actions CI, Pages & Weekly Pulse Workflows](.github/workflows/ci.yml) · [`pages.yml`](.github/workflows/pages.yml) · [`weekly-pulse.yml`](.github/workflows/weekly-pulse.yml)
- [Dockerfile](Dockerfile)
- Example Inputs: [`vn30_core_portfolio.json`](examples/vn30_core_portfolio.json), [`retail_concentrated_portfolio.json`](examples/retail_concentrated_portfolio.json), [`client_holdings_sample.csv`](examples/client_holdings_sample.csv), [`custom_metadata_sample.csv`](examples/custom_metadata_sample.csv)

---

## License & Disclaimer

Licensed under the [MIT License](LICENSE).

*Disclaimer: `vn-em-risk-pulse` is open-source quantitative analytics software for research, risk engineering, and operational due diligence. It does not constitute licensed securities investment advice, discretionary asset management, or a solicitation to buy or sell any financial instrument.*
