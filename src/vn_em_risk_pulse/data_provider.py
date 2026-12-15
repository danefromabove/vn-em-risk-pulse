"""Market data providers (deterministic offline VN30 simulator & optional live vnstock adapter)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Any, Literal

import numpy as np
import pandas as pd
from pydantic import BaseModel

from vn_em_risk_pulse.models import Holding, PortfolioInput


class StockMetadata(BaseModel):
    """Static microstructure and FTSE EM investability metadata for a listed Vietnamese stock."""

    ticker: str
    name: str
    sector: str
    adv_vnd: float
    free_float_pct: float
    foreign_room_left_pct: float
    ftse_em_candidate: bool


@dataclass(frozen=True)
class MarketDataset:
    """Aligned historical price panel, benchmark series, and stock metadata."""

    prices: pd.DataFrame
    benchmark_prices: pd.Series
    metadata: dict[str, StockMetadata]
    source: str
    period_start: str
    period_end: str


VN30_UNIVERSE: dict[str, StockMetadata] = {
    "FPT": StockMetadata(
        ticker="FPT",
        name="FPT Corporation",
        sector="Technology",
        adv_vnd=620_000_000_000.0,
        free_float_pct=82.0,
        foreign_room_left_pct=0.8,
        ftse_em_candidate=True,
    ),
    "VCB": StockMetadata(
        ticker="VCB",
        name="Vietcombank",
        sector="Banking",
        adv_vnd=310_000_000_000.0,
        free_float_pct=22.0,
        foreign_room_left_pct=6.5,
        ftse_em_candidate=True,
    ),
    "BID": StockMetadata(
        ticker="BID",
        name="BIDV",
        sector="Banking",
        adv_vnd=180_000_000_000.0,
        free_float_pct=18.0,
        foreign_room_left_pct=12.8,
        ftse_em_candidate=True,
    ),
    "CTG": StockMetadata(
        ticker="CTG",
        name="VietinBank",
        sector="Banking",
        adv_vnd=240_000_000_000.0,
        free_float_pct=25.0,
        foreign_room_left_pct=3.2,
        ftse_em_candidate=True,
    ),
    "TCB": StockMetadata(
        ticker="TCB",
        name="Techcombank",
        sector="Banking",
        adv_vnd=510_000_000_000.0,
        free_float_pct=70.0,
        foreign_room_left_pct=0.0,
        ftse_em_candidate=False,
    ),
    "MBB": StockMetadata(
        ticker="MBB",
        name="MB Bank",
        sector="Banking",
        adv_vnd=490_000_000_000.0,
        free_float_pct=58.0,
        foreign_room_left_pct=0.0,
        ftse_em_candidate=False,
    ),
    "ACB": StockMetadata(
        ticker="ACB",
        name="Asia Commercial Bank",
        sector="Banking",
        adv_vnd=280_000_000_000.0,
        free_float_pct=78.0,
        foreign_room_left_pct=0.0,
        ftse_em_candidate=False,
    ),
    "HPG": StockMetadata(
        ticker="HPG",
        name="Hoa Phat Group",
        sector="Materials",
        adv_vnd=820_000_000_000.0,
        free_float_pct=64.0,
        foreign_room_left_pct=25.4,
        ftse_em_candidate=True,
    ),
    "VNM": StockMetadata(
        ticker="VNM",
        name="Vinamilk",
        sector="Consumer Staples",
        adv_vnd=260_000_000_000.0,
        free_float_pct=40.0,
        foreign_room_left_pct=48.0,
        ftse_em_candidate=True,
    ),
    "MWG": StockMetadata(
        ticker="MWG",
        name="Mobile World Investment",
        sector="Consumer Discretionary",
        adv_vnd=430_000_000_000.0,
        free_float_pct=72.0,
        foreign_room_left_pct=2.1,
        ftse_em_candidate=True,
    ),
    "MSN": StockMetadata(
        ticker="MSN",
        name="Masan Group",
        sector="Consumer Staples",
        adv_vnd=290_000_000_000.0,
        free_float_pct=52.0,
        foreign_room_left_pct=20.5,
        ftse_em_candidate=True,
    ),
    "VIC": StockMetadata(
        ticker="VIC",
        name="Vingroup",
        sector="Real Estate",
        adv_vnd=340_000_000_000.0,
        free_float_pct=42.0,
        foreign_room_left_pct=36.2,
        ftse_em_candidate=True,
    ),
    "VHM": StockMetadata(
        ticker="VHM",
        name="Vinhomes",
        sector="Real Estate",
        adv_vnd=460_000_000_000.0,
        free_float_pct=30.0,
        foreign_room_left_pct=34.0,
        ftse_em_candidate=True,
    ),
    "GAS": StockMetadata(
        ticker="GAS",
        name="PetroVietnam Gas",
        sector="Utilities",
        adv_vnd=95_000_000_000.0,
        free_float_pct=4.2,
        foreign_room_left_pct=46.8,
        ftse_em_candidate=False,
    ),
    "SSI": StockMetadata(
        ticker="SSI",
        name="SSI Securities",
        sector="Financials",
        adv_vnd=710_000_000_000.0,
        free_float_pct=68.0,
        foreign_room_left_pct=55.0,
        ftse_em_candidate=True,
    ),
    "VND": StockMetadata(
        ticker="VND",
        name="VNDirect Securities",
        sector="Financials",
        adv_vnd=390_000_000_000.0,
        free_float_pct=76.0,
        foreign_room_left_pct=82.0,
        ftse_em_candidate=True,
    ),
}

# (start_price_vnd, annual_alpha_drift, beta_to_vnindex, annual_idio_vol)
_SIM_PARAMS: dict[str, tuple[float, float, float, float]] = {
    "FPT": (98_000.0, 0.16, 0.90, 0.18),
    "VCB": (86_000.0, 0.08, 0.85, 0.14),
    "BID": (45_000.0, 0.07, 0.95, 0.17),
    "CTG": (33_000.0, 0.09, 1.05, 0.19),
    "TCB": (23_500.0, 0.08, 1.12, 0.21),
    "MBB": (24_000.0, 0.08, 1.08, 0.20),
    "ACB": (25_000.0, 0.07, 0.92, 0.16),
    "HPG": (27_500.0, 0.10, 1.22, 0.22),
    "VNM": (68_000.0, 0.03, 0.62, 0.14),
    "MWG": (56_000.0, 0.10, 1.15, 0.24),
    "MSN": (74_000.0, 0.04, 1.05, 0.24),
    "VIC": (43_000.0, -0.04, 1.18, 0.30),
    "VHM": (41_000.0, -0.05, 1.25, 0.29),
    "GAS": (71_000.0, 0.02, 0.68, 0.16),
    "SSI": (32_500.0, 0.09, 1.40, 0.26),
    "VND": (16_500.0, -0.06, 1.48, 0.34),
}


def _stable_tag(text: str) -> int:
    """Return a deterministic positive integer hash independent of Python PYTHONHASHSEED."""
    return sum((idx + 7) * ord(ch) for idx, ch in enumerate(text))


def _garch_vol_envelope(n_steps: int, base_daily_vol: float, shocks: np.ndarray) -> np.ndarray:
    """Compute time-varying GARCH(1,1)-style daily return innovations clipped to HOSE band."""
    if n_steps <= 0:
        return np.empty(0, dtype=float)
    omega = 0.05 * (base_daily_vol ** 2)
    alpha = 0.10
    beta = 0.85
    sigma2 = base_daily_vol ** 2
    out = np.empty(n_steps, dtype=float)
    for t in range(n_steps):
        ret = np.sqrt(sigma2) * shocks[t]
        out[t] = ret
        sigma2 = omega + alpha * (ret ** 2) + beta * sigma2
    return out


class OfflineVNDataProvider:
    """Deterministic offline VN30/VNINDEX generator incorporating HOSE +-7% bands & fat tails."""

    def load(
        self,
        tickers: list[str],
        n_days: int = 756,
        seed: int = 20260921,
    ) -> MarketDataset:
        if not tickers:
            raise ValueError("Must supply at least one ticker to load market data.")
        if n_days < 20:
            raise ValueError("n_days must be at least 20 observations.")

        normalized = [t.strip().upper() for t in tickers]
        unknown = [t for t in normalized if t not in VN30_UNIVERSE]
        if unknown:
            valid = ", ".join(sorted(VN30_UNIVERSE))
            raise ValueError(
                f"Unknown ticker(s): {', '.join(unknown)}. Available offline universe: {valid}"
            )

        dates = pd.bdate_range(end="2026-12-15", periods=n_days)
        n_ret = n_days - 1

        # 1. Shared VNINDEX market factor (invariant across ticker ordering/subsets)
        mkt_rng = np.random.default_rng([seed, 0])
        mkt_t = mkt_rng.standard_t(df=6, size=n_ret) * np.sqrt(4.0 / 6.0)
        mkt_t = mkt_t - float(np.mean(mkt_t))
        # Inject one realistic correction cluster + partial rebound around ~65% into the sample
        if n_ret > 120:
            c_start = int(0.65 * n_ret)
            mkt_t[c_start : min(n_ret, c_start + 8)] -= 0.65
            mkt_t[min(n_ret, c_start + 8) : min(n_ret, c_start + 18)] += 0.35
        mkt_vol = _garch_vol_envelope(n_ret, base_daily_vol=0.15 / np.sqrt(252.0), shocks=mkt_t)
        mkt_rets = np.clip((0.12 / 252.0) + mkt_vol, -0.07, 0.07)

        mkt_prices = np.empty(n_days, dtype=float)
        mkt_prices[0] = 1_250.0
        mkt_prices[1:] = 1_250.0 * np.cumprod(1.0 + mkt_rets)
        benchmark_series = pd.Series(mkt_prices, index=dates, name="VNINDEX")

        # 2. Sector factors (deterministic per sector string)
        sector_cache: dict[str, np.ndarray] = {}
        for sym in normalized:
            sector = VN30_UNIVERSE[sym].sector
            if sector not in sector_cache:
                s_rng = np.random.default_rng([seed, 1, _stable_tag(sector)])
                s_shocks = s_rng.standard_t(df=7, size=n_ret) * np.sqrt(5.0 / 7.0)
                s_shocks = s_shocks - float(np.mean(s_shocks))
                sector_cache[sector] = (0.09 / np.sqrt(252.0)) * s_shocks

        # 3. Per-ticker asset paths (invariant per ticker symbol)
        price_cols: dict[str, np.ndarray] = {}
        meta_out: dict[str, StockMetadata] = {}
        for sym in normalized:
            meta = VN30_UNIVERSE[sym]
            meta_out[sym] = meta
            start_px, alpha_ann, beta_mkt, idio_ann = _SIM_PARAMS[sym]

            t_rng = np.random.default_rng([seed, 2, _stable_tag(sym)])
            t_shocks = t_rng.standard_t(df=5.5, size=n_ret) * np.sqrt(3.5 / 5.5)
            t_shocks = t_shocks - float(np.mean(t_shocks))
            idio_vol = _garch_vol_envelope(n_ret, base_daily_vol=idio_ann / np.sqrt(252.0), shocks=t_shocks)
            sector_ret = 0.55 * sector_cache[meta.sector]

            raw_ret = (alpha_ann / 252.0) + beta_mkt * mkt_rets + sector_ret + idio_vol
            daily_ret = np.clip(raw_ret, -0.07, 0.07)

            path = np.empty(n_days, dtype=float)
            path[0] = start_px
            path[1:] = start_px * np.cumprod(1.0 + daily_ret)
            price_cols[sym] = path

        prices_df = pd.DataFrame(price_cols, index=dates)
        return MarketDataset(
            prices=prices_df,
            benchmark_prices=benchmark_series,
            metadata=meta_out,
            source="offline",
            period_start=str(dates[0].date()),
            period_end=str(dates[-1].date()),
        )


def _normalize_ohlcv_df(raw_df: pd.DataFrame, symbol: str) -> pd.DataFrame:
    """Normalize time/date column or DatetimeIndex OHLCV frame into sorted DatetimeIndex."""
    df = raw_df.copy()
    df.columns = [str(c).strip().lower() for c in df.columns]
    if "time" in df.columns:
        df["_dt"] = pd.to_datetime(df["time"])
        df = df.set_index("_dt")
    elif "date" in df.columns:
        df["_dt"] = pd.to_datetime(df["date"])
        df = df.set_index("_dt")
    elif isinstance(df.index, pd.DatetimeIndex):
        df = df.copy()
    else:
        raise ValueError(f"Market history for '{symbol}' must contain 'time', 'date', or a DatetimeIndex.")

    if "close" not in df.columns:
        raise ValueError(f"Market history for '{symbol}' must contain a 'close' column.")

    df["close"] = pd.to_numeric(df["close"], errors="coerce")
    if "volume" in df.columns:
        df["volume"] = pd.to_numeric(df["volume"], errors="coerce")
    df = df.dropna(subset=["close"]).sort_index()
    if df.empty:
        raise ValueError(f"Market history for '{symbol}' contains zero valid close rows.")
    return df


def _estimate_live_adv_vnd(df: pd.DataFrame, default_adv: float = 50_000_000_000.0) -> float:
    """Estimate trailing 60-day ADV in VND, normalizing thousand-VND close quotes when needed."""
    if "volume" not in df.columns or "close" not in df.columns or df.empty:
        return default_adv
    tail = df.sort_index().tail(60)
    close_s = pd.to_numeric(tail["close"], errors="coerce")
    vol_s = pd.to_numeric(tail["volume"], errors="coerce")
    valid_close = close_s.dropna()
    if valid_close.empty:
        return default_adv
    scale = 1000.0 if float(valid_close.median()) < 1000.0 else 1.0
    turnover = (close_s * scale * vol_s).dropna()
    pos_turnover = turnover[turnover > 0.0]
    if pos_turnover.empty:
        return default_adv
    return float(pos_turnover.mean())


def _build_metadata(sym: str, normalized_df: pd.DataFrame) -> StockMetadata:
    if sym in VN30_UNIVERSE:
        return VN30_UNIVERSE[sym]
    return StockMetadata(
        ticker=sym,
        name=sym,
        sector="Other",
        adv_vnd=_estimate_live_adv_vnd(normalized_df),
        free_float_pct=40.0,
        foreign_room_left_pct=10.0,
        ftse_em_candidate=False,
    )


def _align_panel_to_dataset(
    series_map: dict[str, pd.Series],
    benchmark_raw: pd.Series,
    meta_out: dict[str, StockMetadata],
    source: str,
) -> MarketDataset:
    panel = pd.DataFrame(series_map).dropna()
    aligned_idx = panel.index.intersection(benchmark_raw.index)
    panel = panel.loc[aligned_idx]
    benchmark = benchmark_raw.loc[aligned_idx].rename("VNINDEX")
    if len(panel) < 20:
        raise RuntimeError(
            f"Insufficient overlapping observations (<20 days) from {source} market data source."
        )
    return MarketDataset(
        prices=panel,
        benchmark_prices=benchmark,
        metadata=meta_out,
        source=source,
        period_start=str(panel.index[0].date()),
        period_end=str(panel.index[-1].date()),
    )


class VnstockDataProvider:
    """Live Vietnam market adapter supporting Vnstock Gen 5/6 (`Market`) and legacy `Vnstock()`."""

    @staticmethod
    def _fetch_ohlcv(vnstock_mod: Any, symbol: str, start_dt: str, end_dt: str, is_index: bool = False) -> pd.DataFrame:
        market_cls = getattr(vnstock_mod, "Market", None)
        if market_cls is not None:
            market = market_cls()
            if is_index and hasattr(market, "index"):
                return market.index(symbol).ohlcv(start=start_dt, end=end_dt, interval="1D")
            if hasattr(market, "equity"):
                return market.equity(symbol).ohlcv(start=start_dt, end=end_dt, interval="1D")

        legacy_cls = getattr(vnstock_mod, "Vnstock", None)
        if legacy_cls is not None:
            return legacy_cls().stock(symbol=symbol, source="VCI").quote.history(
                start=start_dt, end=end_dt
            )

        raise RuntimeError(
            "Unsupported vnstock API surface (expected Market().equity().ohlcv or Vnstock().stock().quote.history)."
        )

    def load(
        self,
        tickers: list[str],
        start: str | None = None,
        end: str | None = None,
    ) -> MarketDataset:
        if not tickers:
            raise ValueError("Must supply at least one ticker to load live market data.")

        try:
            import vnstock as vnstock_mod  # type: ignore[import-not-found]
        except ImportError as exc:
            raise RuntimeError(
                "Optional dependency 'vnstock' is not available in this environment. "
                "Following Decree 363/2026/NĐ-CP & Vnstock gen 4/5 transition, supply local broker CSVs "
                "via `data_source='csv'` (`--source csv --prices-dir <dir>`) or `data_source='offline'`."
            ) from exc

        end_dt = end or date.today().isoformat()
        start_dt = start or (date.today() - timedelta(days=365 * 3)).isoformat()
        normalized = [t.strip().upper() for t in tickers]

        series_map: dict[str, pd.Series] = {}
        meta_out: dict[str, StockMetadata] = {}

        try:
            for sym in normalized:
                hist = self._fetch_ohlcv(vnstock_mod, sym, start_dt, end_dt, is_index=False)
                if hist is None or hist.empty:
                    raise RuntimeError(
                        f"Empty price history returned by vnstock for {sym}. "
                        "Check your Decree 363/2026/NĐ-CP Vnstock Gen 6 / broker API key or use "
                        "`--source csv --prices-dir <dir>`."
                    )
                df = _normalize_ohlcv_df(hist, sym)
                series_map[sym] = df["close"].astype(float)
                meta_out[sym] = _build_metadata(sym, df)

            idx_hist = self._fetch_ohlcv(vnstock_mod, "VNINDEX", start_dt, end_dt, is_index=True)
            if idx_hist is None or idx_hist.empty:
                raise RuntimeError("Empty benchmark history returned by vnstock for VNINDEX.")
            idx_df = _normalize_ohlcv_df(idx_hist, "VNINDEX")
            benchmark_raw = idx_df["close"].astype(float)
        except Exception as exc:
            if isinstance(exc, RuntimeError):
                raise
            raise RuntimeError(f"Live vnstock fetch failed: {exc}") from exc

        return _align_panel_to_dataset(series_map, benchmark_raw, meta_out, source="vnstock")


class LocalCSVMarketDataProvider:
    """Decree 363/2026/NĐ-CP compliant BYOD loader reading local `<TICKER>.csv` & `VNINDEX.csv` files."""

    def __init__(self, prices_dir: str | Path) -> None:
        self.prices_dir = Path(prices_dir)

    def _read_symbol_csv(self, symbol: str) -> pd.DataFrame:
        candidates = [
            self.prices_dir / f"{symbol}.csv",
            self.prices_dir / f"{symbol.lower()}.csv",
        ]
        target = next((p for p in candidates if p.is_file()), None)
        if target is None:
            raise ValueError(
                f"Missing local CSV price history for '{symbol}' in {self.prices_dir} "
                f"(expected '{symbol}.csv')."
            )
        raw_df = pd.read_csv(target)
        return _normalize_ohlcv_df(raw_df, symbol)

    def load(self, tickers: list[str]) -> MarketDataset:
        if not tickers:
            raise ValueError("Must supply at least one ticker to load CSV market data.")
        if not self.prices_dir.is_dir():
            raise ValueError(f"Market prices directory does not exist: {self.prices_dir}")

        normalized = [t.strip().upper() for t in tickers]
        series_map: dict[str, pd.Series] = {}
        meta_out: dict[str, StockMetadata] = {}
        for sym in normalized:
            df = self._read_symbol_csv(sym)
            series_map[sym] = df["close"].astype(float)
            meta_out[sym] = _build_metadata(sym, df)

        idx_df = self._read_symbol_csv("VNINDEX")
        benchmark_raw = idx_df["close"].astype(float)
        return _align_panel_to_dataset(series_map, benchmark_raw, meta_out, source="csv")


def get_data_provider(
    source: Literal["offline", "vnstock", "csv"],
    prices_dir: str | Path | None = None,
) -> OfflineVNDataProvider | VnstockDataProvider | LocalCSVMarketDataProvider:
    """Factory returning the configured market data provider."""
    if source == "offline":
        return OfflineVNDataProvider()
    if source == "vnstock":
        return VnstockDataProvider()
    if source == "csv":
        if prices_dir is None:
            raise ValueError("prices_dir is required when data_source='csv'.")
        return LocalCSVMarketDataProvider(prices_dir)
    raise ValueError(f"Unsupported data_source: {source!r}")


def sample_vn30_portfolio() -> PortfolioInput:
    """Return a flagship 10-billion VND post-FTSE institutional VN30 core portfolio."""
    return PortfolioInput(
        name="VN30 Post-FTSE Core Portfolio",
        aum_vnd=10_000_000_000.0,
        holdings=[
            Holding(ticker="FPT", weight=0.18),
            Holding(ticker="HPG", weight=0.16),
            Holding(ticker="VCB", weight=0.14),
            Holding(ticker="SSI", weight=0.12),
            Holding(ticker="MWG", weight=0.10),
            Holding(ticker="VHM", weight=0.10),
            Holding(ticker="VNM", weight=0.10),
            Holding(ticker="CTG", weight=0.10),
        ],
        benchmark="VNINDEX",
        num_trials=12,
        tc_bps_round_trip=40.0,
        adv_participation_cap=0.10,
        annualized_turnover=1.5,
        data_source="offline",
    )
