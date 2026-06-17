from __future__ import annotations

from calendar import month_name
from pathlib import Path


def normalize_name(value: str) -> str:
    return " ".join(value.strip().lower().split())


def format_month(year: int, month: int) -> str:
    return f"{month_name[month]} {year}"


def format_int(value: int) -> str:
    return f"{value:,}"


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]
