"""Tests for offline VN30 and optional vnstock data providers."""

import builtins
import pytest

from vn_em_risk_pulse.data_provider import (
    VN30_UNIVERSE,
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
