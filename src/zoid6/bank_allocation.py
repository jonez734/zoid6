"""zoid6's install-time bank allocation, read from zoid6.json (its ``bank_accounts`` section).

This is zoid6's own configuration. bed's JSON stays app-agnostic and never holds these figures.

    "bank_accounts": {
        "install_pool": 10000000,
        "apps": { "empyre": 100000, "casino": 100000 }
    }
"""

from __future__ import annotations

import json
from typing import Any, Dict

from zoid6.api.handler import get_bundled_config_path

SECTION = "bank_accounts"


def load(path: str | None = None) -> Dict[str, Any]:
    """Return ``{"pool": int, "apps": {name: int}}`` from zoid6.json, refusing a missing or inconsistent section."""
    with open(path or get_bundled_config_path(), "r", encoding="utf-8") as f:
        cfg = json.load(f)
    section = cfg.get(SECTION)
    if not isinstance(section, dict):
        raise ValueError(f"zoid6.json has no '{SECTION}' section")
    pool = section.get("install_pool")
    apps = section.get("apps")
    if isinstance(pool, bool) or not isinstance(pool, int) or pool <= 0:
        raise ValueError(f"{SECTION}.install_pool must be a positive whole number")
    if not isinstance(apps, dict):
        raise ValueError(f"{SECTION}.apps must be an object")
    for name, value in apps.items():
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f"{SECTION}.apps.{name} must be a non-negative whole number")
    if sum(apps.values()) > pool:
        raise ValueError(f"{SECTION}: the apps ({sum(apps.values())}) exceed the pool ({pool})")
    return {"pool": pool, "apps": dict(apps)}
