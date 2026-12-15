# Market Data Sources & Decree 363/2026/NĐ-CP Compliance

Under Vietnam **Decree 363/2026/NĐ-CP** (effective Nov 11, 2026) governing automated financial data access and securities APIs, **Vnstock Generations 4 and 5 were shut down on Nov 10, 2026** and unpublished from PyPI (`https://pypi.org/simple/vnstock/`), transitioning to local BYOD broker API / file-based normalization (Gen 6).

`vn-em-risk-pulse` implements a three-mode `get_data_provider` architecture aligned with this regulatory regime:

| Mode | CLI Flag | Provider Class | Use Case & Regulatory Posture |
| :--- | :--- | :--- | :--- |
| **`offline`** (default) | `--source offline` | `OfflineVNDataProvider` | Deterministic 756-day VN30 GARCH/HOSE ±7% model (`seed=20260921`). Zero external network dependency; reproducible benchmarks & CI. |
| **`csv`** (BYOD Broker Export) | `--source csv --prices-dir <dir>` | `LocalCSVMarketDataProvider` | **100% Decree 363/2026/NĐ-CP & Decree 13 PDPL compliant.** Reads client-owned `<TICKER>.csv` + `VNINDEX.csv` (`date`/`time`, `close`, optional `volume`) entirely offline on client infrastructure. |
| **`vnstock`** (Gen 5/6 + Legacy) | `--source vnstock` | `VnstockDataProvider` | Supports both `vnstock.Market().equity(sym).ohlcv()` / `Market().index("VNINDEX").ohlcv()` (Gen 5/6) and legacy `Vnstock().stock().quote.history()`. Requires a local Vnstock Gen 6 / broker-licensed Python environment. |

## Observed Environment Check (2026-12-15)

- `uv pip install -e ".[dev,live]"` against PyPI fails because `vnstock` is no longer hosted on the public PyPI registry following the Nov 10, 2026 transition.
- Local read-only verification against pre-installed `vnstock==4.0.5` prints the official service shutdown & Decree 363/2026/NĐ-CP notice and returns empty output unless paired with a local broker API / Gen 6 feed.
- Therefore, **local BYOD broker CSV ingestion (`--source csv --prices-dir`)** is the primary production path for Tier-1 B2B client engagements.

### Expected Local CSV Format (`--prices-dir <dir>`)

Create one CSV per portfolio ticker (e.g. `FPT.csv`, `VCB.csv`) plus `VNINDEX.csv` in `<dir>`:

```csv
date,close,volume
2026-11-02,135000,4800000
2026-11-03,136200,5100000
```

Run an audit on client holdings + local broker prices cleanly:

```bash
vn-risk-pulse import-csv \
  --csv client_holdings.csv \
  --source csv \
  --prices-dir /path/to/client_ohlcv \
  --out-dir out/client-live-audit
```
