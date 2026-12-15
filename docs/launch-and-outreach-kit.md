# Launch & Outreach Kit: VN EM Risk Pulse

Ready-to-use GitHub metadata, bilingual Proof-of-Work launch posts, and B2B cold-outreach templates aligned with [b2b-offer-and-legal-checklist.md](b2b-offer-and-legal-checklist.md).

---

## 1. GitHub Repository Metadata

- **About / Description:**
  `Vietnam Emerging-Market Quant Audit, HOSE ±7% Liquidity Stress & Deflated Sharpe Gate Engine (Post-FTSE 2026–2030)`
- **Topics:**
  `vietnam-equities`, `ftse-emerging-market`, `quantitative-finance`, `deflated-sharpe-ratio`, `hose`, `risk-management`, `fastapi`, `python`

---

## 2. Bilingual Proof-of-Work Launch Post (LinkedIn / Quant Communities)

### English Version

As Vietnam moves into the post-FTSE Secondary Emerging Market regime (2026–2030), most backtests and pitchbooks still ignore two realities that decide institutional survivability on HOSE: **limit-down liquidity evaporation** and **multiple-testing overfitting**.

I built **`vn-em-risk-pulse`** — an open-source quant risk, liquidity & statistical gate engine (`Python 3.13 + FastAPI + deterministic 756d VN30 model + optional vnstock live adapter`):

Running 3 benchmark mandates through `vn-risk-pulse` (`seed=20260921`, `Rf=4.50%`, `10%` ADV participation cap, `2.5x` HOSE ±7% floor stress horizon):

1. **Scale breaks Grade-A liquidity (`10B` → `500B VND`):**
   - `VN30 Core (10B VND)`: **Liquidity Grade A**, **100.0%** FTSE EM ready, `0.07d` stress exit, **+20.39%** gross / **+19.79%** net (`0.888` Net Sharpe).
   - `FTSE EM Mandate (500B VND)`: Drops to **Liquidity Grade C** — `1d` liquidation capacity falls to **69.4%**, weighted HOSE stress DTL jumps to **3.83d** (**6.05d** worst name, **9.07d** exit on 3 consecutive -7% floors).
2. **Hidden FTSE EM bottlenecks & cost erosion:**
   - `Retail Concentrated (50B VND)`: Only **60.0%** FTSE EM ready (`TCB` `0.0%` remaining FOL room + `GAS` `4.2%` free float vs `15%` rule). `6.0x` turnover + market impact creates **520.6 bps/yr** drag, collapsing `+5.35%` gross down to `+2.35%` net (`-0.000` Net Sharpe) and **-29.65%** (**-14.82B VND**) under a 2022 Bond/Margin Crunch replay.
3. **DSR catches overfit even at +20.39% gross return:**
   - Searching 12 variants over 3.00 years leaves `MinTRL = 3.18 yrs` and `DSR = 0.473` (`FAIL` gate), while searching 250 variants crushes Retail DSR to **0.005** (`MinTRL = 137.61 yrs`).

Repo (MIT, reproducible CLI + web cockpit): `https://github.com/danefromabove/vn-em-risk-pulse`

*Disclaimer: Open-source quantitative risk diagnostic tooling for research and due diligence only; not licensed investment advice.*

---

### Bản Tiếng Việt

Khi thị trường chứng khoán Việt Nam bước vào giai đoạn nâng hạng FTSE Secondary Emerging Market (2026–2030), phần lớn backtest và báo cáo hiệu suất vẫn bỏ qua hai điểm mù sống còn của sàn HOSE: **tắc thanh khoản khi cổ phiếu nằm sàn ±7%** và **ảo giác lợi nhuận do thử nghiệm quá nhiều biến thể (overfitting)**.

Mình vừa public **`vn-em-risk-pulse`** — công cụ kiểm định rủi ro đuôi, thanh khoản vi cấu trúc HOSE & Deflated Sharpe Ratio (`Python + FastAPI + bộ giả lập VN30 756 ngày tất định + adapter vnstock tùy chọn`):

Kết quả chạy đối chiếu 3 danh mục chuẩn trên `vn-risk-pulse` (`seed=20260921`, `Rf=4.50%`, trần tham gia `10%` ADV/ngày, hệ số kẹt thanh khoản `2.5x` khi HOSE -7%):

1. **Quy mô vốn biến rổ blue-chip Grade A thành rủi ro thanh khoản Grade C:**
   - `VN30 Core (10 tỷ VND)`: **Liquidity Grade A**, **100.0%** đạt chuẩn FTSE EM, thoát hàng stress `0.07 ngày`, lợi suất gộp **+20.39%** / ròng **+19.79%** (Net Sharpe **0.888**).
   - `FTSE EM Mandate (500 tỷ VND)`: Tụt xuống **Liquidity Grade C** — khả năng thoát 1 ngày chỉ còn **69.4%**, DTL stress bình quân **3.83 ngày** (mã chậm nhất **6.05 ngày**, kịch bản sập hệ thống 3 phiên sàn mất **9.07 ngày**).
2. **Chi phí ẩn & điểm nghẽn room ngoại / free-float:**
   - `Retail Concentrated (50 tỷ VND)`: Chỉ đạt **60.0%** FTSE EM (`TCB` hết room ngoại `0.0%` và `GAS` free-float `4.2% < 15%`). Vòng quay `6.0x/năm` + trượt giá tạo chi phí **520.6 bps/năm**, kéo lãi gộp `+5.35%` xuống `+2.35%` ròng (Net Sharpe **-0.000**), lỗ **-29.65%** (**-14.82 tỷ VND**) ở kịch bản khủng hoảng trái phiếu/margin 2022.
3. **DSR bắt lỗi overfit ngay cả khi lãi gộp +20.39%:**
   - Dù `PSR = 0.945`, việc thử `12` biến thể trên chuỗi 3 năm khiến `MinTRL = 3.18 năm` và `DSR = 0.473` (chạm cờ `FAIL`), còn danh mục thử `250` biến thể rớt DSR về **0.005** (`MinTRL = 137.61 năm`).

Source code & báo cáo mẫu (MIT): `https://github.com/danefromabove/vn-em-risk-pulse`

*Lưu ý: Phần mềm mã nguồn mở phục vụ kỹ thuật đo lường rủi ro và nghiên cứu định lượng, không phải tư vấn đầu tư chứng khoán được cấp phép hay cam kết lợi nhuận.*

---

## 3. Cold-Outreach Templates (Preserving Legal Firewalls)

### Template A — Head of Risk / Quant / Research (VN Securities Firm / AMC)
**Subject:** Open-source HOSE -7% liquidity & DSR diagnostic tool for post-FTSE VN30 portfolios

> Hi [Name],
>
> Watching [Firm]'s ETF/institutional coverage ahead of FTSE EM index inflows, I open-sourced **`vn-em-risk-pulse`** (`https://github.com/danefromabove/vn-em-risk-pulse`) to measure three execution gaps specific to Vietnam equities:
> - HOSE ±7% limit-down DTL compression (e.g., how scaling a 100% FTSE VN30 basket from 10B to 500B VND shifts worst-name stress exit from `0.11d` to `6.05d` and systemic 3-floor crash exit to `9.07d`),
> - FTSE EM eligibility bottlenecks (FOL `0%` & free-float `< 15%` screens),
> - Bailey–López de Prado `DSR` / `MinTRL` checks against multiple-testing backtest inflation.
>
> If your risk or quant team wants a fixed-scope **5-day technical software audit** calibrated to your internal CSV/vnstock feed (delivering automated `JSON/MD/HTML` risk diagnostics — strictly software engineering tooling, non-advisory and zero PII storage under Decree 13/PDPL), happy to share a sample `audit.html` pack.
>
> Best,
> [Your Name / danefromabove]

---

### Template B — Global Remote Hiring Manager (EM Quant / Risk Data Engineer)
**Subject:** Python Quant Risk Engine built for FTSE EM Vietnam Market Microstructure

> Hi [Name],
>
> For your open [Role Title] role, I built **`vn-em-risk-pulse`** (`https://github.com/danefromabove/vn-em-risk-pulse`) as a compact engineering sample combining Pydantic v2 finite-JSON guards, NumPy/SciPy daily-frequency PSR/DSR/MinTRL testing, HOSE limit-down liquidity modeling, FastAPI REST APIs, and 28 TDD unit/integration tests in Python 3.13 + GitHub Actions CI.
>
> Highlights in [docs/case-study-vn-em-post-ftse.md](case-study-vn-em-post-ftse.md) demonstrate cleanly separating microstructure execution drag (`72.2 bps` vs `520.6 bps`) and multiple-testing decay (`DSR = 0.473` at 12 trials vs `0.005` at 250 trials) inside a zero-external-CDN interactive cockpit.
>
> Would welcome a 15-minute technical chat on how this quantitative engineering background maps to [Team/Desk].
>
> Best,
> [Your Name / danefromabove]

---

### Template C — Family Office / Private Investment Desk (Diagnostic Software Sprint)
**Subject:** Independent liquidity & drawdown stress report (`HTML` diagnostic sample)

> Anh/Chị [Name],
>
> Mình gửi anh/chị xem qua công cụ đo lường rủi ro danh mục Việt Nam mình vừa công bố tại `https://github.com/danefromabove/vn-em-risk-pulse`. Khi chạy thử trên bộ tham số VN30 chuẩn, rổ tập trung quay vòng cao (`50 tỷ VND`, `4 mã`, `6.0x/năm`) chịu chi phí ẩn lên tới `520.6 bps/năm`, kéo lãi gộp `+5.35%` về gần hòa vốn ròng (`+2.35%`, Net Sharpe `-0.000`) và sụt `-29.65%` khi tái lập cú sốc trái phiếu/margin 2022.
>
> Nếu bên mình cần một **gói kiểm định phần mềm định lượng 5 ngày** (Tier 1: `JSON` + `HTML` báo cáo chi tiết từng mã theo ADV thực, kịch bản stress HOSE -7% và kiểm tra tập trung ngành; thuần kỹ thuật phần mềm đo lường rủi ro, không tư vấn mua bán và ký NDA/bảo mật dữ liệu không lưu PII), mình có thể chạy mẫu minh họa trên dữ liệu giả lập hoặc cấu hình danh mục ẩn danh để anh/chị đánh giá trước.
>
> Trân trọng,
> [Your Name]
