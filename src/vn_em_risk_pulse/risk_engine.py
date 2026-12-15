"""Portfolio tail-risk, drawdown, relative benchmark, and concentration engine."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
from scipy import stats

from vn_em_risk_pulse.data_provider import StockMetadata
from vn_em_risk_pulse.models import RiskMetrics, TimeSeriesPoint, finite_float

TRADING_DAYS_PER_YEAR = 252.0
_Z_95_LOWER = -1.6448536269514722


def compute_portfolio_returns(prices: pd.DataFrame, weights: dict[str, float]) -> pd.Series:
    """Compute weighted simple daily portfolio return series from asset price columns."""
    missing = [ticker for ticker in weights if ticker not in prices.columns]
    if missing:
        raise ValueError(f"Missing price series for ticker(s): {', '.join(missing)}")

    ordered_tickers = list(weights.keys())
    weight_vec = np.array([weights[t] for t in ordered_tickers], dtype=float)
    asset_rets = prices[ordered_tickers].pct_change().dropna()
    if asset_rets.empty:
        raise ValueError("Price panel has insufficient rows to compute daily returns.")

    port_vals = asset_rets.to_numpy(dtype=float) @ weight_vec
    return pd.Series(port_vals, index=asset_rets.index, name="portfolio_return")


def compute_asset_annualized_vols(prices: pd.DataFrame) -> dict[str, float]:
    """Return annualized sample volatility for each ticker column in prices."""
    rets = prices.pct_change().dropna()
    vols: dict[str, float] = {}
    for col in rets.columns:
        std_d = float(rets[col].std(ddof=1)) if len(rets) > 1 else 0.0
        vols[str(col)] = finite_float(std_d * math.sqrt(TRADING_DAYS_PER_YEAR), 0.25)
    return vols


def _max_drawdown_stats(returns: pd.Series) -> tuple[float, int, pd.Series]:
    """Return (max_drawdown, longest_underwater_streak_days, drawdown_series)."""
    cum_wealth = (1.0 + returns).cumprod()
    running_peak = cum_wealth.cummax()
    dd = (cum_wealth / running_peak) - 1.0
    max_dd = finite_float(float(dd.min()), 0.0) if not dd.empty else 0.0

    longest_streak = 0
    current_streak = 0
    for val in dd.to_numpy(dtype=float):
        if val < -1e-12:
            current_streak += 1
            if current_streak > longest_streak:
                longest_streak = current_streak
        else:
            current_streak = 0
    return max_dd, longest_streak, dd


def _cornish_fisher_var_95(mean_r: float, std_r: float, skew_val: float, excess_kurt: float) -> float:
    """Compute 1-day 95% Cornish-Fisher VaR (non-negative loss) with inversion guard."""
    if std_r <= 1e-12:
        return max(0.0, finite_float(-mean_r, 0.0))

    # Clamp skew and excess kurtosis inside a stable monotone expansion region (Maillard-style guard)
    s_eff = max(-2.5, min(2.5, skew_val))
    k_eff = max(0.0, min(10.0, excess_kurt))
    z = _Z_95_LOWER
    z_cf_ret = (
        z
        + ((z ** 2 - 1.0) / 6.0) * s_eff
        + ((z ** 3 - 3.0 * z) / 24.0) * k_eff
        - ((2.0 * z ** 3 - 5.0 * z) / 36.0) * (s_eff ** 2)
    )
    z_cf_loss = max(-z_cf_ret, abs(z) * 0.5)
    return max(0.0, finite_float(-mean_r + std_r * z_cf_loss, 0.0))


def compute_risk_metrics(
    portfolio_returns: pd.Series,
    benchmark_returns: pd.Series,
    weights: dict[str, float],
    metadata: dict[str, StockMetadata],
    risk_free_annual: float = 0.045,
) -> tuple[RiskMetrics, list[TimeSeriesPoint]]:
    """Compute return, tail-risk, benchmark tracking, concentration metrics, and curve points."""
    aligned = pd.concat(
        [portfolio_returns.rename("port"), benchmark_returns.rename("bench")],
        axis=1,
    ).dropna()
    if len(aligned) < 2:
        raise ValueError("Need at least 2 aligned return observations to compute risk metrics.")

    r = aligned["port"]
    b = aligned["bench"]
    n = len(r)
    r_np = r.to_numpy(dtype=float)
    b_np = b.to_numpy(dtype=float)

    compounded = float(np.prod(1.0 + r_np))
    ann_return = (
        finite_float((compounded ** (TRADING_DAYS_PER_YEAR / n)) - 1.0, -1.0)
        if compounded > 0.0
        else -1.0
    )

    mean_r = float(np.mean(r_np))
    std_r = float(np.std(r_np, ddof=1))
    ann_vol = finite_float(std_r * math.sqrt(TRADING_DAYS_PER_YEAR), 0.0)
    rf_daily = risk_free_annual / TRADING_DAYS_PER_YEAR
    excess = r_np - rf_daily

    if std_r <= 1e-12:
        ann_vol = 0.0
        sharpe = 0.0
        sortino = 0.0
        skew_val = 0.0
        kurt_val = 0.0
        var_95_cf = 0.0
    else:
        sharpe = finite_float((float(np.mean(excess)) / std_r) * math.sqrt(TRADING_DAYS_PER_YEAR), 0.0)
        downside = np.minimum(excess, 0.0)
        downside_dev = float(np.sqrt(np.mean(downside ** 2)))
        sortino = (
            finite_float((float(np.mean(excess)) / downside_dev) * math.sqrt(TRADING_DAYS_PER_YEAR), 0.0)
            if downside_dev > 1e-12
            else 0.0
        )
        skew_val = finite_float(float(stats.skew(r_np, bias=False)), 0.0)
        kurt_val = finite_float(float(stats.kurtosis(r_np, fisher=True, bias=False)), 0.0)
        var_95_cf = _cornish_fisher_var_95(mean_r, std_r, skew_val, kurt_val)

    losses = -r_np
    var_95 = max(0.0, finite_float(float(np.quantile(losses, 0.95)), 0.0))
    tail_95 = losses[losses >= np.quantile(losses, 0.95)]
    cvar_95 = max(var_95, finite_float(float(np.mean(tail_95)), var_95)) if tail_95.size else var_95

    var_99 = max(var_95, finite_float(float(np.quantile(losses, 0.99)), var_95))
    tail_99 = losses[losses >= np.quantile(losses, 0.99)]
    cvar_99 = max(var_99, finite_float(float(np.mean(tail_99)), var_99)) if tail_99.size else var_99

    max_dd, max_dd_days, dd_series = _max_drawdown_stats(r)

    var_b = float(np.var(b_np, ddof=1))
    if var_b > 1e-16 and std_r > 1e-12:
        cov_rb = float(np.cov(r_np, b_np, ddof=1)[0, 1])
        beta = finite_float(cov_rb / var_b, 0.0)
    else:
        beta = 0.0

    active = r_np - b_np
    active_std = float(np.std(active, ddof=1))
    if active_std <= 1e-12:
        tracking_error = 0.0
        info_ratio = 0.0
    else:
        tracking_error = finite_float(active_std * math.sqrt(TRADING_DAYS_PER_YEAR), 0.0)
        info_ratio = finite_float(
            (float(np.mean(active)) * TRADING_DAYS_PER_YEAR) / tracking_error, 0.0
        )

    hhi = finite_float(sum(w ** 2 for w in weights.values()), 1.0)
    effective_n = finite_float(1.0 / hhi if hhi > 1e-12 else float(len(weights)), 1.0)

    sector_weights: dict[str, float] = {}
    for sym, w in weights.items():
        sector = metadata[sym].sector if sym in metadata else "Other"
        sector_weights[sector] = round(sector_weights.get(sector, 0.0) + float(w), 6)

    cum_p = (1.0 + r).cumprod() - 1.0
    cum_b = (1.0 + b).cumprod() - 1.0
    start_dt = (pd.Timestamp(aligned.index[0]) - pd.tseries.offsets.BDay(1)).date()
    ts_points: list[TimeSeriesPoint] = [
        TimeSeriesPoint(
            date=str(start_dt),
            portfolio_cum_return=0.0,
            benchmark_cum_return=0.0,
            portfolio_drawdown=0.0,
        )
    ]
    for idx, cp, cb, ddv in zip(
        aligned.index,
        cum_p.to_numpy(dtype=float),
        cum_b.to_numpy(dtype=float),
        dd_series.to_numpy(dtype=float),
    ):
        ts_points.append(
            TimeSeriesPoint(
                date=str(pd.Timestamp(idx).date()),
                portfolio_cum_return=finite_float(cp, 0.0),
                benchmark_cum_return=finite_float(cb, 0.0),
                portfolio_drawdown=finite_float(ddv, 0.0),
            )
        )

    metrics = RiskMetrics(
        annualized_return=ann_return,
        annualized_vol=ann_vol,
        sharpe_ratio=sharpe,
        sortino_ratio=sortino,
        max_drawdown=max_dd,
        max_drawdown_duration_days=max_dd_days,
        var_95_hist=var_95,
        cvar_95_hist=cvar_95,
        var_99_hist=var_99,
        cvar_99_hist=cvar_99,
        var_95_cf=var_95_cf,
        skewness=skew_val,
        excess_kurtosis=kurt_val,
        beta=beta,
        tracking_error=tracking_error,
        information_ratio=info_ratio,
        hhi_concentration=hhi,
        effective_n=effective_n,
        sector_weights=sector_weights,
    )
    return metrics, ts_points
