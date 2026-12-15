# B2B Offer Ladder & Regulatory / Legal Compliance Checklist

This playbook packages `vn-em-risk-pulse` as a commercial quantitative diagnostic product and engineering service for Vietnam asset managers, securities brokerages, corporate treasuries, family offices, and global Emerging-Market desks evaluating post-FTSE Vietnam allocations.

---

## 1. B2B Service & Product Offer Ladder

| Tier | Offer Name | Target Buyer | Turnaround | Suggested Pricing | Core Deliverables |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Tier 0** | Open-Source Core (`MIT`) | Quant devs, recruiters, EM analysts | Self-serve | Free (Public GitHub) | CLI (`vn-risk-pulse`), deterministic VN30 engine, REST API, dashboard |
| **Tier 1** | **VN EM Portfolio Liquidity & Stress Audit** | Family offices, HNW funds, local AMCs | 5 business days | **\$1,200 – \$3,000** (30–75M VND) | Client portfolio audit (`JSON`, `MD`, executive `HTML`/PDF), FTSE FOL/float bottlenecks, HOSE -7% exit schedule, 60-min IC review |
| **Tier 2** | **Backtest Anti-Overfit & Slippage Gate Sprint** | Prop desks, quant funds, VIFC fintechs | 2–4 weeks | **\$3,500 – \$8,000** | Custom PSR/DSR/MinTRL CI gate, HOSE/HNX tick & market-impact calibration, private data connector (`vnstock` / internal SQL) |
| **Tier 3** | **Fractional Quant Risk Retainer** | Institutional desks & multi-strategy teams | Monthly | **\$2,500 – \$5,000 / mo** | Scheduled rebalance pre-trade risk audits, factor decay tracking, stress-test updates, custom dashboard extensions |

---

## 2. Five Mandatory Legal & Regulatory Clauses (Vietnam & Global MSA Checklist)

Always attach these boundaries in Master Services Agreements (MSA) / Statements of Work (SOW):

1. **Software Engineering & Quantitative Diagnostic Scope (Non-Advisory Firewall)**
   - Explicitly state that services consist solely of statistical software engineering, historical simulation, and liquidity analytics.
   - Expressly exclude licensed securities investment advisory (*tư vấn đầu tư chứng khoán* under Vietnam Law on Securities 54/2019/QH14), discretionary portfolio management, and trade brokerage execution.
2. **Intellectual Property & Open-Core Split**
   - Public core engine remains licensed under MIT (`LICENSE`).
   - Client owns generated audit outputs and bespoke client configuration/integration scripts delivered under paid SOW; vendor retains reusable non-client-specific mathematical modules.
3. **Market Data & Personal Data Protection Law (PDPL) Compliance**
   - Client warrants proper licensing for any proprietary market feeds (`FiinPro`, `Bloomberg`, `LSEG`, broker APIs) plugged into private deployments; open-source `vnstock` / public feeds are used strictly within upstream rate limits and terms.
   - Architecture processes zero investor PII / KYC records (anonymized ticker/weight JSON only), maintaining strict compliance with Vietnam Decree 13/2023/ND-CP & PDPL.
4. **Statistical Model Limitations & No Guarantee of Returns**
   - Historical VaR, Cornish-Fisher VaR, HOSE limit-down multipliers, PSR/DSR, and stress-shock scenarios rely on historical distributions and structural assumptions.
   - Contract states zero warranty of future strategy returns, execution fills, or capital preservation.
5. **Objective Acceptance Criteria & Liability Cap**
   - SOW acceptance depends on deterministic schema compliance, passing test suites (`pytest`), and timely delivery of audit artifacts (`audit.json`, `audit.md`, `audit.html`) — never on subsequent market P&L.
   - Cap aggregate vendor contractual liability to total fees paid under the applicable SOW.
