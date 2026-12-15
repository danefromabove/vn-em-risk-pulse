# Statement of Work (SOW): Tier-1 Portfolio Liquidity, Tail-Risk & Validation Software Audit

**Document Version:** `v1.0`  
**Provider:** `[Provider Legal Name / Independent Quantitative Systems Engineer]`  
**Client:** `[Client Legal Entity Name]`  
**Effective Date:** `[YYYY-MM-DD]`  
**Reference Engine:** `vn-em-risk-pulse` (MIT Open-Core Risk Engine + Client Delivery Bundle)

---

## 1. Scope of Engineering Deliverables (Strictly Non-Advisory Tooling)

Provider shall configure and run a fixed-scope **5-business-day** quantitative diagnostic software pipeline on Client-supplied anonymized holdings data (`CSV` / `JSON`), delivering:

1. **Automated Quantitative Audit Bundle (`audit.json`, `audit.md`, `audit.html`):**
   - Historical & Cornish-Fisher tail risk (`VaR`/`CVaR` 95%/99%), max drawdown streak, concentration (`HHI` / `Effective N`),
   - HOSE microstructure liquidity & ±7% floor stress exit schedule (`days_to_liquidate_hose_stress`, 1d/5d capacity, square-root market impact, annualized transaction-cost drag),
   - FTSE Secondary EM eligibility screen (`ADV >= 20B VND`, free-float `>= 15%`, remaining foreign ownership room),
   - Bailey–López de Prado `PSR`, `DSR`, `MinTRL`, and Transaction Cost Sensitivity matrix (`0..100 bps`).
2. **Before-vs-After FTSE Rebalance Comparison Pack (`comparison.json`, `comparison.md`, `comparison.html`):**
   - Rule-based liquidity & concentration stress scenario comparison (quantifying deltas in FTSE readiness, cost drag, and Vietnam historical stress shocks).
3. **Executive Technical Walkthrough (60 minutes):**
   - Engineering explanation of data pipelines, diagnostic definitions, model assumptions, and reproducible local CLI execution.

---

## 2. Commercial Schedule & Cashflow Milestones

- **Fixed Engagement Fee:** `[USD 1,500 – 3,000 / VND 35,000,000 – 75,000,000]` (excluding applicable VAT/withholding taxes).
- **Payment Terms (Hard Gate):**
  - **50% Upfront Deposit** due upon SOW execution prior to ingestion setup or model calibration.
  - **50% Final Milestone Payment** due within five (5) business days after delivery of the verified Audit & Comparison artifact bundle.

---

## 3. Mandatory Legal, IP & Regulatory Firewalls

### Clause 3.1 — Non-Advisory Engineering Scope (Law on Securities 54/2019/QH14 Firewall)
Provider operates strictly as a quantitative software & data engineering vendor. Nothing in the software, generated HTML/Markdown/JSON reports, stress simulations, or walkthrough discussions constitutes licensed securities investment advisory (*tư vấn đầu tư chứng khoán*), discretionary portfolio management, asset valuation for regulatory filing, or brokerage solicitation. Client retains sole fiduciary and investment decision-making authority over all trades and asset allocations.

### Clause 3.2 — Intellectual Property & Open-Core Separation
- The core open-source engine (`vn-em-risk-pulse`) remains licensed under the MIT License (`LICENSE`).
- Upon receipt of full payment, Client owns exclusive rights to the generated audit reports (`audit.*`, `comparison.*`) and any Client-specific configuration files created exclusively under this SOW.
- Provider retains all ownership and reuse rights over general-purpose algorithms, libraries, stress heuristics, and non-Client-identifying software components developed prior to or independently of Client's confidential data.

### Clause 3.3 — Data Licensing & Decree 363 / PDPL Compliance (Decree 363/2026/NĐ-CP & Decree 13/2023/ND-CP)
- Client warrants it holds valid licenses/permissions for any third-party vendor or securities-firm API feeds supplied (`FiinPro`, `Bloomberg`, `LSEG`, broker APIs, or Client-exported OHLCV CSVs processed locally under Decree 363/2026/NĐ-CP). Provider neither redistributes third-party market feeds nor retains Client broker API keys on external servers.
- Input payloads consist solely of ticker symbols, portfolio weights/AUM, and execution cost assumptions. **Zero investor Personally Identifiable Information (PII), KYC records, or account identifiers** are ingested, processed, or stored.

### Clause 3.4 — Model Limitations & No Performance Warranty
All metrics (`VaR`, `CVaR`, `PSR`/`DSR`, `MinTRL`, `DTL`, and Vietnam stress shocks) are backward-looking statistical estimates or stylized structural scenarios. Provider makes **no representation, warranty, or guarantee** regarding future portfolio returns, execution fills under real market limit-down locks, or capital preservation.

### Clause 3.5 — Objective Acceptance Criteria & Liability Cap
- **Definition of "Done":** Acceptance is determined strictly by technical criteria: (a) deterministic schema compliance (`allow_nan=False`), (b) 100% passing unit & integration test suite (`pytest`), and (c) delivery of the complete HTML/Markdown/JSON report bundle within the agreed timeline — never by subsequent portfolio profit or loss.
- **Limitation of Liability:** Provider's maximum aggregate liability arising under or in connection with this SOW (whether in contract, tort, or otherwise) shall strictly not exceed the total fees actually paid by Client under this SOW.
