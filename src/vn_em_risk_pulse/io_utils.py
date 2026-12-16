"""CSV and JSON portfolio loaders for client holdings onboarding."""

from __future__ import annotations

import csv
import math
from pathlib import Path
from typing import Any

from vn_em_risk_pulse.data_provider import StockMetadata
from vn_em_risk_pulse.models import Holding, PortfolioInput


def load_portfolio_from_csv(
    csv_path: Path,
    name: str | None = None,
    **overrides: Any,
) -> PortfolioInput:
    """Parse `ticker,value_vnd` or `ticker,weight` CSV into a validated PortfolioInput."""
    if not csv_path.exists():
        raise ValueError(f"CSV portfolio file not found: {csv_path}")

    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError("CSV file is empty or missing a header row.")

        col_map = {col.strip().lower(): col for col in reader.fieldnames if col is not None}
        if "ticker" not in col_map:
            raise ValueError("CSV header must include a 'ticker' column.")

        has_value = "value_vnd" in col_map
        has_weight = "weight" in col_map
        if not has_value and not has_weight:
            raise ValueError("CSV header must include either 'value_vnd' or 'weight'.")

        ticker_col = col_map["ticker"]
        val_col = col_map.get("value_vnd")
        wt_col = col_map.get("weight")

        raw_rows: list[tuple[str, float]] = []
        seen: set[str] = set()
        use_value_mode = False

        rows = list(reader)
        if not rows:
            raise ValueError("CSV file contains zero holding rows.")

        # Prefer value_vnd when populated across all rows; otherwise fall back to weight.
        if has_value and all((r.get(val_col or "") or "").strip() for r in rows):
            use_value_mode = True

        for idx, row in enumerate(rows, start=2):
            sym = (row.get(ticker_col) or "").strip().upper()
            if not sym:
                raise ValueError(f"Empty ticker on CSV line {idx}.")
            if sym in seen:
                raise ValueError(f"Duplicate ticker '{sym}' on CSV line {idx}.")
            seen.add(sym)

            raw_num = (row.get(val_col if use_value_mode else wt_col or "") or "").strip()
            try:
                num = float(raw_num.replace(",", ""))
            except ValueError as exc:
                raise ValueError(f"Invalid numeric value for '{sym}' on CSV line {idx}: {raw_num!r}") from exc
            if not math.isfinite(num) or num <= 0.0:
                raise ValueError(f"Value for '{sym}' on CSV line {idx} must be finite and positive (got {num}).")
            raw_rows.append((sym, num))

    total = sum(v for _, v in raw_rows)
    if use_value_mode:
        weights = [v / total for _, v in raw_rows]
        derived_aum = total
    else:
        if abs(total - 100.0) <= 0.1:
            weights = [v / total for _, v in raw_rows]
        elif abs(total - 1.0) <= 1e-3:
            weights = [v / total for _, v in raw_rows]
        else:
            raise ValueError(f"CSV weights must sum to 1.0 (or 100.0 for percent); got {total:.4f}.")
        derived_aum = 10_000_000_000.0

    holdings = [Holding(ticker=sym, weight=w) for (sym, _), w in zip(raw_rows, weights)]
    payload: dict[str, Any] = {
        "name": name or csv_path.stem.replace("_", " ").replace("-", " ").title(),
        "aum_vnd": derived_aum,
        "holdings": holdings,
    }
    for key, val in overrides.items():
        if val is not None:
            payload[key] = val

    return PortfolioInput(**payload)


def load_portfolio_file(path: Path, **overrides: Any) -> PortfolioInput:
    """Load a PortfolioInput from either a `.json` or `.csv` file."""
    if not path.exists():
        raise ValueError(f"Portfolio file not found: {path}")
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return load_portfolio_from_csv(path, **overrides)
    if suffix == ".json":
        portfolio = PortfolioInput.model_validate_json(path.read_text(encoding="utf-8"))
        updates = {k: v for k, v in overrides.items() if v is not None}
        return portfolio.model_copy(update=updates) if updates else portfolio
    raise ValueError(f"Unsupported portfolio file extension '{suffix}'; expected .json or .csv.")


def _parse_bool(raw: str, default: bool) -> bool:
    cleaned = raw.strip().lower()
    if not cleaned:
        return default
    if cleaned in {"1", "true", "yes", "y"}:
        return True
    if cleaned in {"0", "false", "no", "n"}:
        return False
    raise ValueError(f"Invalid boolean flag for ftse_em_candidate: {raw!r}")


def load_metadata_csv(csv_path: Path) -> dict[str, StockMetadata]:
    """Load custom StockMetadata overrides for any HOSE/HNX ticker from a CSV file."""
    if not csv_path.exists():
        raise ValueError(f"Metadata CSV file not found: {csv_path}")

    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError("Metadata CSV is empty or missing a header row.")
        col_map = {col.strip().lower(): col for col in reader.fieldnames if col is not None}
        required = {"ticker", "adv_vnd", "free_float_pct", "foreign_room_left_pct"}
        missing = sorted(required - set(col_map))
        if missing:
            raise ValueError(f"Metadata CSV missing required column(s): {', '.join(missing)}")

        rows = list(reader)
        if not rows:
            raise ValueError("Metadata CSV contains zero stock rows.")

        out: dict[str, StockMetadata] = {}
        for idx, row in enumerate(rows, start=2):
            sym = (row.get(col_map["ticker"]) or "").strip().upper()
            if not sym:
                raise ValueError(f"Empty ticker on metadata CSV line {idx}.")
            if sym in out:
                raise ValueError(f"Duplicate ticker '{sym}' on metadata CSV line {idx}.")

            adv_vnd = float((row.get(col_map["adv_vnd"]) or "0").replace(",", "").strip())
            ff_pct = float((row.get(col_map["free_float_pct"]) or "0").replace(",", "").strip())
            fol_pct = float((row.get(col_map["foreign_room_left_pct"]) or "0").replace(",", "").strip())
            if adv_vnd < 0.0 or not math.isfinite(adv_vnd):
                raise ValueError(f"Invalid adv_vnd for '{sym}' on metadata CSV line {idx}: {adv_vnd}")
            if not (0.0 <= ff_pct <= 100.0) or not (0.0 <= fol_pct <= 100.0):
                raise ValueError(f"Percentages for '{sym}' on line {idx} must be within [0, 100].")

            name_val = (row.get(col_map.get("name", "")) or sym).strip() or sym
            sector_val = (row.get(col_map.get("sector", "")) or "Other").strip() or "Other"
            default_cand = adv_vnd >= 20_000_000_000.0 and ff_pct >= 15.0 and fol_pct > 0.0
            cand_raw = row.get(col_map.get("ftse_em_candidate", "")) or ""
            ftse_cand = _parse_bool(cand_raw, default_cand)

            out[sym] = StockMetadata(
                ticker=sym,
                name=name_val,
                sector=sector_val,
                adv_vnd=adv_vnd,
                free_float_pct=ff_pct,
                foreign_room_left_pct=fol_pct,
                ftse_em_candidate=ftse_cand,
            )
        return out
