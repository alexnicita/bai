from __future__ import annotations

from buildamericaindex.utils.utils import (
    format_int,
    format_month,
    normalize_name,
    repo_root,
)


def test_formatting_and_paths() -> None:
    assert normalize_name("  San   Francisco ") == "san francisco"
    assert format_month(2026, 4) == "April 2026"
    assert format_int(16572) == "16,572"
    assert (repo_root() / "buildamericaindex").exists()
