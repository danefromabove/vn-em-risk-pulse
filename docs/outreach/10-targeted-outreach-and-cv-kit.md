# 10 Targeted Outreach Messages & Quant/Risk ATS CV + LinkedIn Kit

- **Handle:** `danefromabove` | **Identity Placeholders:** `[Họ tên]`, `[Email]`, `[LinkedIn URL]` *(update once in `config/site.json` to wire all live web CTAs)*
- **GitHub Repo:** `https://github.com/danefromabove/vn-em-risk-pulse`
- **Live Self-Serve CSV Checker & Showcase:** `https://danefromabove.github.io/vn-em-risk-pulse/` *(prospects & recruiters can drop a CSV directly in-browser, inspect Before-vs-After FTSE rebalance deltas, save A4 PDF, or click pre-filled Audit / Hiring CTAs)*

> **Legal Guardrail Check:** All Vietnam B2B messages restrict scope to quantitative risk diagnostic software (`CSV`/`JSON` → `HTML`/`MD`/`JSON`), client-owned Decree `363/2026/NĐ-CP` BYOD feeds, Decree `13/2023/ND-CP` PDPL zero-PII compliance, and explicitly exclude licensed investment advisory (*tư vấn đầu tư chứng khoán* under Law on Securities `54/2019/QH14`).

---

## Part 1: 5 Vietnam B2B Tier-1 Software Audit Outreach Drafts

### Target 1 — SSI Securities / SSIAM (Head of Quantitative Research / Institutional Risk)
**Subject:** Công cụ đo thanh khoản sàn HOSE ±7% & DSR cho danh mục hậu nâng hạng FTSE (`vn-em-risk-pulse`)

> Kính gửi Anh/Chị `[Tên]`,
>
> Quan sát SSI/SSIAM đẩy mạnh hạ tầng và sản phẩm đón dòng vốn ngoại hậu nâng hạng FTSE Secondary Emerging Market, em gửi anh/chị xem qua công cụ kiểm định rủi ro định lượng mã nguồn mở mà em vừa xây dựng cho cấu trúc vi mô sàn HOSE:
> - **Live Showcase:** `https://danefromabove.github.io/vn-em-risk-pulse/`
> - **Source (MIT):** `https://github.com/danefromabove/vn-em-risk-pulse`
>
> Điểm cốt lõi trên dữ liệu mô phỏng VN30 756 ngày: cùng một rổ blue-chip FTSE (`100.0%` investable), khi nâng quy mô từ `10 tỷ VND` (Grade A, `0.07 ngày` stress exit) lên `500 tỷ VND`, tỷ lệ thoát 1 ngày giảm về `69.4%` và mã chậm nhất mất **`6.05 ngày`** ở trạng thái HOSE -7% (**`9.07 ngày`** nếu 3 phiên sàn liên tiếp). Kèm cổng **Deflated Sharpe Ratio** bắt lỗi thử nghiệm đa biến (`DSR = 0.473` ở 12 trials dù lãi gộp `+20.39%` / Net Sharpe `0.888`).
>
> Toàn bộ engine chạy offline/BYOD (`--source csv --prices-dir`) tuân thủ **Nghị định 363/2026/NĐ-CP** và không lưu PII (**Nghị định 13/PDPL**). Nếu team Quantitative Research/Risk của SSI quan tâm một **gói Audit phần mềm kỹ thuật 5 ngày (Tier-1 SOW)** chạy thử trên dữ liệu nội bộ ẩn danh (thuần phần mềm đo lường rủi ro, không tư vấn đầu tư), em xin phép đặt lịch trao đổi kỹ thuật 20 phút.
>
> Trân trọng,
> `[Họ tên]` (`danefromabove`) | `[Email]` | `[LinkedIn URL]`

---

### Target 2 — Dragon Capital (Head of Risk / Quantitative Portfolio Analytics)
**Subject:** Open-source HOSE ±7% stress exit & FTSE EM eligibility screener for Vietnam equity mandates

> Dear `[Name]`,
>
> Following Dragon Capital's ongoing institutional leadership through Vietnam's FTSE Secondary Emerging Market transition, I built an open-source diagnostic engine tailored to HOSE limit-down microstructure and foreign-room constraints:
> - **Interactive Reports:** `https://danefromabove.github.io/vn-em-risk-pulse/`
> - **GitHub:** `https://github.com/danefromabove/vn-em-risk-pulse`
>
> Key measured insights in the showcase include:
> 1. **AUM Scale Friction:** Shifting a 100% FTSE-investable VN30 basket from `10B` (`Grade A`) to `500B VND` (`Grade C`) pushes weighted HOSE stress DTL to `3.83d` and worst-holding exit to `6.05d` (`9.07d` on systemic 3-floor lockups).
> 2. **FOL & Float Screens:** Automated Before-vs-After rebalancing lifts FTSE EM investability **`60.0% -> 100.0%`**, trims total annual cost drag **`520.6 -> 111.6 bps`**, and cuts modeled 2022 Bond/Margin Crunch losses **`14.82B -> 13.68B VND`**.
> 3. **Decree 363/2026/NĐ-CP & PDPL Safe:** Runs 100% air-gapped via client-supplied OHLCV CSVs (`--source csv --prices-dir`) with zero investor PII.
>
> Happy to share the sample comparison HTML pack or scope a fixed **5-day quantitative diagnostic sprint** for your Risk team (software tooling only, non-advisory).
>
> Best regards,
> `[Họ tên]` (`danefromabove`) | `[Email]` | `[LinkedIn URL]`

---

### Target 3 — VinaCapital (VP Risk / Portfolio Structuring & Public Equities)
**Subject:** Reproducible VaR/CVaR, DSR gate & 2022 stress pack for Vietnam public equity sleeves

> Dear `[Name]`,
>
> Sharing a compact Python 3.13 quantitative risk toolkit I recently open-sourced for post-FTSE Vietnam portfolios: **`vn-em-risk-pulse`** (`https://danefromabove.github.io/vn-em-risk-pulse/`).
>
> Rather than duplicating factor discovery, it wraps four institutional checks into reproducible CLI/FastAPI/Docker artifacts (`audit.json`, `audit.html`, `comparison.html`) with strict `allow_nan=False` schema guarantees:
> - Inversion-protected 95% Cornish-Fisher VaR alongside historical 95%/99% VaR/CVaR,
> - Daily-frequency Bailey–López de Prado **PSR / DSR / MinTRL** (`DSR = 0.005` on 250-trial overfit vs `0.473` at 12 trials),
> - 4 localized Vietnam stress tests (2022 Bond & Margin Crunch, Foreign EM Outflow, VND FX & Policy Rate Shock, 3x HOSE -7% Floors),
> - Local BYOD broker CSV loader built for **Decree 363/2026/NĐ-CP** compliance.
>
> If useful to VinaCapital's risk operations, I'd welcome a 15-minute walkthrough or a fixed-scope **5-day Tier-1 software audit** against anonymized holdings exports.
>
> Best regards,
> `[Họ tên]` (`danefromabove`) | `[Email]` | `[LinkedIn URL]`

---

### Target 4 — Vietcap / HSC Institutional Brokerage (Head of Institutional Execution & Foreign Access)
**Subject:** Pre-trade HOSE liquidity & FTSE investability audit engine for foreign institutional blocks

> Kính gửi Anh/Chị `[Tên]`,
>
> Với áp lực xử lý lệnh khối ngoại hậu nâng hạng FTSE dưới cơ chế không ký quỹ trước (NPF), em vừa hoàn thiện **`vn-em-risk-pulse`** — hệ thống phần mềm kiểm định thanh khoản vi cấu trúc HOSE và độ sẵn sàng FTSE EM (`https://danefromabove.github.io/vn-em-risk-pulse/`).
>
> Ở tab *Before vs. After FTSE Rebalance* trên bản demo, hệ thống tự động nhận diện các mã chặn room ngoại (`TCB` 0%) hoặc thiếu free-float (`GAS` 4.2% < 15%) và xuất báo cáo HTML đối chiếu mức cải thiện: FTSE investable tăng từ `60.0% -> 100.0%`, chi phí trượt giá & vòng quay giảm `520.6 -> 111.6 bps/năm`, và `Effective N` tăng từ `3.77 -> 5.88`.
>
> Toàn bộ mã nguồn xử lý dữ liệu CSV nội bộ tại chỗ theo đúng **Nghị định 363/2026/NĐ-CP** (không gửi dữ liệu/API key ra ngoài, không lưu PII, thuần công cụ kỹ thuật theo Luật Chứng khoán `54/2019/QH14`). Rất mong có 20 phút trao đổi xem team Institutional Research/Execution của `[Vietcap/HSC]` có nhu cầu tích hợp API (`/api/audit`, `/api/compare`) hoặc gói Audit 5 ngày không ạ.
>
> Trân trọng,
> `[Họ tên]` (`danefromabove`) | `[Email]` | `[LinkedIn URL]`

---

### Target 5 — TCBS / Vietnam Private Wealth & Family Office (Wealth Tech / Managing Principal)
**Subject:** Cắt chi phí ẩn 520 bps/năm & stress test danh mục tập trung qua báo cáo HTML 5 ngày

> Anh/Chị `[Tên]` thân mến,
>
> Nhiều danh mục cổ phiếu tập trung 4–5 mã và quay vòng cao (`6.0x/năm`) nhìn trên bề mặt vẫn có lãi gộp nhưng thực tế bị chi phí giao dịch, thuế bán và trượt giá ăn mòn gần hết hiệu suất ròng.
>
> Em vừa mở công khai công cụ **`vn-em-risk-pulse`** (`https://danefromabove.github.io/vn-em-risk-pulse/`) kèm case thực nghiệm trên rổ tập trung `50 tỷ VND` (`VHM/VND/TCB/GAS`):
> - Tổng chi phí ẩn ước tính **`520.6 bps/năm`** kéo lãi gộp `+5.35%` xuống còn `+2.35%` ròng (**Net Sharpe `-0.000`**), sụt **`-29.65%` (`-14.82 tỷ VND`)** ở kịch bản tái lập trái phiếu/margin 2022.
> - Sau bước tái cân bằng giữ kỷ luật FTSE & giảm vòng quay, chi phí giảm về **`111.6 bps/năm`**, Net Sharpe lên **`0.47`**, và mức lỗ kịch bản 2022 giảm từ `14.82 tỷ -> 13.68 tỷ VND`.
>
> Nếu bên mình muốn chạy thử **gói kiểm định phần mềm 5 ngày** (Tier-1: nạp file CSV danh mục ẩn danh → xuất bộ báo cáo HTML/JSON chi tiết thanh khoản từng mã và 4 kịch bản stress; thuần kỹ thuật phần mềm đo lường rủi ro, không tư vấn mua bán cổ phiếu cụ thể), anh/chị nhắn lại em gửi file SOW mẫu kèm lịch trao đổi ngắn nhé.
>
> Trân trọng,
> `[Họ tên]` (`danefromabove`) | `[Email]` | `[LinkedIn URL]`

---

## Part 2: 5 Global Remote Quant / Risk / Data Engineering Outreach Drafts

### Target 6 — APAC / Global EM Hedge Fund (VP Quantitative Research — Singapore / Remote)
**Subject:** Python Quant Engineer: FTSE EM Microstructure, HOSE Liquidity Stress & DSR Validation

> Hi `[Name]`,
>
> For `[Fund]`'s Emerging Market / systematic engineering needs, I built **`vn-em-risk-pulse`** (`https://github.com/danefromabove/vn-em-risk-pulse` · Live Demos: `https://danefromabove.github.io/vn-em-risk-pulse/`).
>
> In 36 TDD tests across Python `3.11–3.13`, it implements:
> - **Bailey–López de Prado PSR/DSR/MinTRL** strictly in daily Sharpe space (demonstrating `DSR` drop from `0.473` at 12 trials to `0.005` at 250 trials while preserving trial counts honestly during rebalancing),
> - **Exchange-limit liquidity modeling** (showing `10B -> 500B VND` scaling turns a `Grade A` VN30 core into a `6.05d` / `9.07d` `Grade C` exit bottleneck under ±7% limit-downs),
> - **Decree 363/2026/NĐ-CP compliant BYOD CSV & Vnstock Gen 5/6 adapters**.
>
> I'd love 15 minutes to discuss how my quantitative engineering & risk validation background fits `[Team/Desk]`.
>
> Best,
> `[Họ tên]` (`danefromabove`) | `[Email]` | `[LinkedIn URL]`

---

### Target 7 — Global EM ETF Issuer / Index Desk (Portfolio Risk Analyst — London / Remote)
**Subject:** Automated EM Index Investability (FOL + Free-Float) & Stress DTL Engine

> Hi `[Name]`,
>
> With Vietnam stepping into the FTSE Secondary Emerging Market index, passive tracking desks face two asymmetric execution traps that standard global risk models miss: zero-FOL bank blocks and `2.5x` HOSE ±7% limit-down DTL expansion.
>
> I built an open-source reference engine (**`vn-em-risk-pulse`** — live HTML comparison pack at `https://danefromabove.github.io/vn-em-risk-pulse/`) that automatically screens `ADV >= 20B VND`, `free float >= 15%`, and FOL remaining room, generating Before-vs-After rebalance deltas (`60.0% -> 100.0%` FTSE investable, `-409.0 bps` annual cost drag reduction).
>
> Happy to discuss how this engineering skillset translates to `[Firm]`'s EM index risk & rebalancing workflows.
>
> Best,
> `[Họ tên]` (`danefromabove`) | `[Email]` | `[LinkedIn URL]`

---

### Target 8 — Systematic / Multi-Asset Prop Firm (Quantitative Risk Developer — Global Remote)
**Subject:** Engineering Sample: Deterministic GARCH Tail Risk, Strict Finite-JSON Pydantic & DSR Gates

> Hi `[Name]`,
>
> Sharing a compact Python 3.13 engineering sample aligned with `[Firm]`'s Quantitative Risk Developer opening: **`vn-em-risk-pulse`** (`https://github.com/danefromabove/vn-em-risk-pulse`).
>
> Highlights relevant to production risk engines:
> - Recursive Pydantic v2 `_FiniteModel` guarantees zero `NaN`/`Inf` leakage (`allow_nan=False`) across REST & CLI outputs,
> - Monotonicity-guarded 95% Cornish-Fisher VaR preventing tail inversion under extreme negative skewness,
> - Zero-vol and zero-ADV edge-case invariants verified by 36 `pytest` tests + 3-version GitHub Actions CI + non-root `Docker`,
> - Zero-CDN FastAPI/SVG interactive cockpit (`static/index.html`) + automated before/after portfolio delta engine.
>
> Live report showcase: `https://danefromabove.github.io/vn-em-risk-pulse/` — available for a technical screen anytime this week.
>
> Best,
> `[Họ tên]` (`danefromabove`) | `[Email]` | `[LinkedIn URL]`

---

### Target 9 — Financial Risk / AI Governance Fintech SaaS (Founding Quant / Data Engineer — US/EU Remote)
**Subject:** Full-Stack Risk Engineering: Pydantic Finite Guards, Automated HTML Packs & FastAPI

> Hi `[Name]`,
>
> I noticed `[Company]` is scaling automated risk/model governance workflows. To show how I ship end-to-end financial tooling solo from TDD architecture to deployment, here is **`vn-em-risk-pulse`** (`https://danefromabove.github.io/vn-em-risk-pulse/`):
> - Core Python statistical & liquidity engines (`risk_engine`, `liquidity_engine`, `validation_engine`, `stress_engine`, `comparator`),
> - Client CSV onboarding (`ticker,value_vnd` / `weight`) with auto AUM derivation & XSS-escaped HTML5 executive reporting,
> - Zero-CDN FastAPI cockpit + non-root Dockerfile + static Pages showcase built cleanly via CLI (`vn-risk-pulse build-showcase`).
>
> Would welcome connecting for `[Role]` or a focused technical project sprint.
>
> Best,
> `[Họ tên]` (`danefromabove`) | `[Email]` | `[LinkedIn URL]`

---

### Target 10 — Boutique Quant Advisory / APAC Risk Consultancy (Fractional Quant Risk Modeler — Remote SOW)
**Subject:** Plug-and-Play EM Backtest Validation & Liquidity Audit Stack (Fixed-Scope SOW Ready)

> Hi `[Name]`,
>
> If `[Consultancy]` ever needs extra bandwidth on **model validation, PSR/DSR backtest auditing, or APAC/Vietnam liquidity stress modeling**, I packaged my open-core stack at `https://danefromabove.github.io/vn-em-risk-pulse/`.
>
> It pairs cleanly with existing client alpha pipelines (`quant-vn` style validation gates) and ships complete with strict `pytest` acceptance tests, Docker deployment, and non-advisory software engineering SOW templates (`docs/templates/tier1-audit-sow-template.md`).
>
> Open to white-label sub-contracting or Tier-1 diagnostic collaborations—happy to share a sample pack.
>
> Best,
> `[Họ tên]` (`danefromabove`) | `[Email]` | `[LinkedIn URL]`

---

## Part 3: LinkedIn & ATS CV Ready-to-Paste Kit

### LinkedIn Headlines (3 Options)
1. **Global Remote Focus:** `Quantitative Risk & Data Engineer | Python · Tail-Risk (VaR/CVaR, DSR) · Market Microstructure Liquidity · FastAPI`
2. **Dual-Track Hybrid:** `Quantitative Risk & AI Systems Engineer | Post-FTSE Vietnam EM Microstructure · Anti-Overfit Validation (PSR/DSR) · Python/FastAPI`
3. **B2B Consulting Focus:** `Quantitative Risk Infrastructure Engineer | Portfolio Liquidity Stress, Backtest Validation & Institutional Audit Tooling`

### LinkedIn About (English + Vietnamese)

**English:**
> Quantitative Risk & Financial Data Systems Engineer focused on building deterministic, testable risk infrastructure for Emerging Market equities (Python 3.11–3.13, NumPy/SciPy, Pydantic v2, FastAPI, Docker).
>
> Recently open-sourced **VN EM Risk Pulse** (`https://danefromabove.github.io/vn-em-risk-pulse/`) — an institutional tail-risk, HOSE ±7% limit-down liquidity stress, FTSE EM investability, and Bailey–López de Prado Deflated Sharpe Ratio engine backed by 36 TDD tests and multi-version CI. Highlights include modeling how `10B -> 500B VND` mandate scaling compresses 1-day liquidity (`100% -> 69.4%`) into a `6.05d–9.07d` stress exit horizon, and automating Before-vs-After rebalancing that cuts total cost drag (`520.6 -> 111.6 bps`) while screening FOL/free-float bottlenecks.
>
> Open to **Global Remote Quant / Risk Engineering roles** and **fixed-scope B2B diagnostic software sprints** (non-advisory risk tooling, Decree 363 & PDPL zero-PII compliant). Reach me at `[Email]` or check `@danefromabove` on GitHub.

**Tiếng Việt:**
> Kỹ sư Hệ thống Định lượng & Quản trị Rủi ro Tài chính (`Python`, `FastAPI`, `Docker`, `NumPy/SciPy`, `Pydantic v2`), tập trung vào hạ tầng đo lường rủi ro đuôi, thanh khoản vi cấu trúc HOSE và kiểm định chống overfit cho thị trường mới nổi hậu nâng hạng FTSE.
>
> Dự án mã nguồn mở tiêu biểu: **VN EM Risk Pulse** (`https://danefromabove.github.io/vn-em-risk-pulse/`) — bộ engine kiểm định 36 test cases (TDD) hỗ trợ nạp dữ liệu CSV nội bộ chuẩn **Nghị định 363/2026/NĐ-CP** & không lưu PII (**Nghị định 13/PDPL**), xuất báo cáo đối chiếu `JSON / MD / HTML5` chỉ trong 1 lệnh CLI.
>
> Sẵn sàng trao đổi cơ hội **Remote Quant / Risk Data Engineer (Global)** và các **gói xây dựng phần mềm kiểm định rủi ro định kỳ / Tier-1 Audit (thuần kỹ thuật, phi tư vấn)** tại Việt Nam & APAC. Liên hệ: `[Email]`.

### 6 ATS-Optimized CV Bullet Points
- Architected **`vn-em-risk-pulse`**, an institutional Vietnam Emerging-Market risk, liquidity & backtest validation engine (`Python 3.13`, `FastAPI`, `Pydantic v2`, `SciPy`) with 36 TDD unit/integration tests and GitHub Actions CI across Python `3.11–3.13`.
- Implemented **Bailey–López de Prado PSR, DSR, and MinTRL** validation strictly in daily Sharpe space alongside a `[0..100] bps` transaction-cost erosion grid, catching false-positive backtest overfitting (`DSR = 0.473` at 12 trials; `0.005` at 250 trials).
- Modeled **HOSE ±7% limit-down liquidity stress** (`2.5x` exit horizon), square-root market impact, and FTSE Secondary EM readiness (`ADV >= 20B VND`, `free float >= 15%`, open FOL room), quantifying Grade-A (`0.07d`) to Grade-C (`6.05d–9.07d`) scaling cliffs from `10B` to `500B VND`.
- Built an automated **Before-vs-After FTSE rebalance comparator** (`io_utils.py`, `comparator.py`) ingesting client `CSV`/`JSON` portfolios (`60.0% -> 100.0%` FTSE readiness, `520.6 -> 111.6 bps` cost drag, `-0.00 -> +0.47` Net Sharpe) with `html.escape` XSS-safe HTML5 report packs.
- Engineered recursive finite-JSON guards (`allow_nan=False`), zero-volatility Sharpe/Sortino fallbacks, zero-ADV illiquidity handling, and monotonicity-protected 95% Cornish-Fisher VaR invariants across REST (`/api/audit`, `/api/compare`) and CLI delivery surfaces.
- Designed **Decree 363/2026/NĐ-CP** compliant offline BYOD OHLCV CSV and Vnstock Gen 5/6 `Market` adapters packaged in a non-root `Docker` container and zero-CDN GitHub Pages executive showcase.
