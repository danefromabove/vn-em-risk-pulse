"""Tests for offline VN30 and optional vnstock data providers."""

import builtins
import pytest

from vn_em_risk_pulse.data_provider import (
    VN30_UNIVERSE,
    LocalCSVMarketDataProvider,
    OfflineVNDataProvider,
    VnstockDataProvider,
    get_data_provider,
    sample_vn30_portfolio,
)


def test_universe_contains_core_vn30_constituents() -> None:
    assert len(VN30_UNIVERSE) >= 12
    for sym in ["FPT", "VCB", "HPG", "MWG", "SSI", "VNM", "VIC", "VHM", "GAS"]:
        assert sym in VN30_UNIVERSE
        meta = VN30_UNIVERSE[sym]
        assert meta.adv_vnd > 0
        assert 0.0 <= meta.free_float_pct <= 100.0
        assert 0.0 <= meta.foreign_room_left_pct <= 100.0


def test_offline_provider_is_deterministic_and_invariant_per_ticker() -> None:
    provider = OfflineVNDataProvider()
    ds1 = provider.load(["FPT", "VCB", "HPG"], n_days=504, seed=20260921)
    ds2 = provider.load(["fpt", "vcb", "hpg"], n_days=504, seed=20260921)
    ds_reordered = provider.load(["HPG", "FPT", "SSI"], n_days=504, seed=20260921)

    assert list(ds1.prices.columns) == ["FPT", "VCB", "HPG"]
    assert len(ds1.prices) == 504
    assert len(ds1.benchmark_prices) == 504
    assert ds1.prices.equals(ds2.prices)
    assert ds1.benchmark_prices.equals(ds2.benchmark_prices)
    assert not ds1.prices.isna().any().any()
    assert (ds1.prices > 0).all().all()
    assert (ds1.benchmark_prices > 0).all()

    # Invariant across portfolio composition changes
    assert ds1.benchmark_prices.equals(ds_reordered.benchmark_prices)
    assert ds1.prices["FPT"].equals(ds_reordered.prices["FPT"])

    # Daily log/simple returns stay within HOSE +-7% daily band (plus minor floating epsilon)
    daily_rets = ds1.prices.pct_change().dropna()
    assert (daily_rets <= 0.070001).all().all()
    assert (daily_rets >= -0.070001).all().all()


def test_offline_provider_rejects_unknown_ticker() -> None:
    provider = OfflineVNDataProvider()
    with pytest.raises(ValueError, match="UNKNOWN_XYZ"):
        provider.load(["FPT", "UNKNOWN_XYZ"])

    with pytest.raises(ValueError, match="at least one ticker"):
        provider.load([])


def test_get_data_provider_and_sample_portfolio() -> None:
    p = sample_vn30_portfolio()
    assert abs(sum(h.weight for h in p.holdings) - 1.0) <= 1e-6
    assert isinstance(get_data_provider("offline"), OfflineVNDataProvider)
    assert isinstance(get_data_provider("vnstock"), VnstockDataProvider)


def test_vnstock_provider_raises_clear_error_when_missing(monkeypatch: pytest.MonkeyPatch) -> None:
    real_import = builtins.__import__

    def fake_import(name, *args, **kwargs):
        if name == "vnstock" or name.startswith("vnstock."):
            raise ImportError("No module named 'vnstock'")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", fake_import)
    provider = VnstockDataProvider()
    with pytest.raises(RuntimeError, match="vnstock"):
        provider.load(["FPT", "VCB"])


def test_vnstock_provider_parses_mocked_prices_and_computes_live_adv(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import sys
    import types
    import pandas as pd

    dates = pd.bdate_range(end="2026-12-15", periods=30)

    class _FakeQuote:
        def __init__(self, symbol: str) -> None:
            self.symbol = symbol

        def history(self, start: str, end: str) -> pd.DataFrame:  # noqa: ARG002
            if self.symbol == "VNINDEX":
                return pd.DataFrame({"time": dates, "close": [1250.0 + i for i in range(30)]})
            if self.symbol == "DGC":
                # VCI thousand-VND close unit (100.0 = 100,000 VND) * 1.5M shares = 150B VND/day
                return pd.DataFrame(
                    {
                        "time": dates,
                        "close": [100.0 + 0.2 * i for i in range(30)],
                        "volume": [1_500_000.0] * 30,
                    }
                )
            return pd.DataFrame(
                {
                    "time": dates,
                    "close": [98.0 + 0.1 * i for i in range(30)],
                    "volume": [5_000_000.0] * 30,
                }
            )

    class _FakeStock:
        def __init__(self, symbol: str) -> None:
            self.quote = _FakeQuote(symbol)

    class _FakeVnstock:
        def stock(self, symbol: str, source: str = "VCI") -> _FakeStock:  # noqa: ARG002
            return _FakeStock(symbol)

    fake_mod = types.ModuleType("vnstock")
    fake_mod.Vnstock = _FakeVnstock  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "vnstock", fake_mod)

    ds = VnstockDataProvider().load(["FPT", "DGC"], start="2026-10-01", end="2026-12-15")
    assert ds.source == "vnstock"
    assert list(ds.prices.columns) == ["FPT", "DGC"]
    assert len(ds.prices) == 30
    assert ds.metadata["FPT"].adv_vnd == VN30_UNIVERSE["FPT"].adv_vnd
    assert ds.metadata["DGC"].adv_vnd > 140_000_000_000.0


def test_vnstock_v5_v6_market_api_adapter(monkeypatch: pytest.MonkeyPatch) -> None:
    import sys
    import types
    import pandas as pd

    dates = pd.bdate_range(end="2026-12-15", periods=30)

    class _FakeEquity:
        def __init__(self, symbol: str) -> None:
            self.symbol = symbol

        def ohlcv(self, start: str, end: str, interval: str = "1D") -> pd.DataFrame:  # noqa: ARG002
            if self.symbol == "DGC":
                return pd.DataFrame(
                    {
                        "date": dates,
                        "close": [100.0 + 0.2 * i for i in range(30)],
                        "volume": [1_500_000.0] * 30,
                    }
                )
            return pd.DataFrame(
                {
                    "date": dates,
                    "close": [98.0 + 0.1 * i for i in range(30)],
                    "volume": [5_000_000.0] * 30,
                }
            )

    class _FakeIndex:
        def ohlcv(self, start: str, end: str, interval: str = "1D") -> pd.DataFrame:  # noqa: ARG002
            return pd.DataFrame({"date": dates, "close": [1260.0 + i for i in range(30)]})

    class _FakeMarket:
        def equity(self, symbol: str) -> _FakeEquity:
            return _FakeEquity(symbol)

        def index(self, symbol: str) -> _FakeIndex:  # noqa: ARG002
            return _FakeIndex()

    fake_mod = types.ModuleType("vnstock")
    fake_mod.Market = _FakeMarket  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "vnstock", fake_mod)

    ds = VnstockDataProvider().load(["FPT", "DGC"], start="2026-10-01", end="2026-12-15")
    assert ds.source == "vnstock"
    assert list(ds.prices.columns) == ["FPT", "DGC"]
    assert len(ds.prices) == 30
    assert ds.metadata["FPT"].adv_vnd == VN30_UNIVERSE["FPT"].adv_vnd
    assert ds.metadata["DGC"].adv_vnd > 140_000_000_000.0


def test_local_csv_market_data_provider(tmp_path) -> None:  # type: ignore[no-untyped-def]
    import pandas as pd

    dates = pd.bdate_range(end="2026-12-15", periods=30)
    pd.DataFrame({"date": dates, "close": [1250.0 + i for i in range(30)]}).to_csv(
        tmp_path / "VNINDEX.csv", index=False
    )
    pd.DataFrame(
        {
            "date": dates,
            "close": [98.0 + 0.1 * i for i in range(30)],
            "volume": [4_000_000.0] * 30,
        }
    ).to_csv(tmp_path / "FPT.csv", index=False)
    pd.DataFrame(
        {
            "date": dates,
            "close": [100.0 + 0.2 * i for i in range(30)],
            "volume": [1_500_000.0] * 30,
        }
    ).to_csv(tmp_path / "DGC.csv", index=False)

    provider = get_data_provider("csv", prices_dir=tmp_path)
    assert isinstance(provider, LocalCSVMarketDataProvider)
    ds = provider.load(["FPT", "DGC"])
    assert ds.source == "csv"
    assert list(ds.prices.columns) == ["FPT", "DGC"]
    assert len(ds.prices) == 30
    assert ds.metadata["FPT"].adv_vnd == VN30_UNIVERSE["FPT"].adv_vnd
    assert ds.metadata["DGC"].adv_vnd > 140_000_000_000.0

    with pytest.raises(ValueError, match="MISSING"):
        provider.load(["FPT", "MISSING"])
