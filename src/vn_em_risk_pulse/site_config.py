"""Centralized site/CTA configuration loader (`config/site.json`)."""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel

_REPO_URL = "https://github.com/danefromabove/vn-em-risk-pulse"
_SHOWCASE_URL = "https://danefromabove.github.io/vn-em-risk-pulse/"


class SiteConfig(BaseModel):
    """Single source of truth for owner handle, showcase links, and lead-capture CTAs."""

    owner_handle: str = "danefromabove"
    owner_display_name: str = "danefromabove"
    repo_url: str = _REPO_URL
    showcase_url: str = _SHOWCASE_URL
    audit_request_url: str = (
        f"{_REPO_URL}/issues/new?title=%5BTier-1%20Audit%5D%20Portfolio%20Liquidity%20%26%20DSR%20Request"
    )
    hiring_contact_url: str = (
        f"{_REPO_URL}/issues/new?title=%5BQuant%2FRisk%20Role%5D%20Engineering%20Conversation"
    )
    linkedin_url: str = ""
    contact_email: str = ""


def load_site_config(config_path: Path | None = None) -> SiteConfig:
    """Load site/CTA settings from `config/site.json` if present, falling back cleanly."""
    default_path = Path(__file__).resolve().parents[2] / "config" / "site.json"
    target = config_path or default_path
    if target.is_file():
        return SiteConfig.model_validate_json(target.read_text(encoding="utf-8"))
    return SiteConfig()
