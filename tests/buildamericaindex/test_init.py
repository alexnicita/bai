from __future__ import annotations

from pathlib import Path

import buildamericaindex


def test_package_version() -> None:
    assert buildamericaindex.__version__ == "0.1.0"


def test_python_sources_have_mirrored_tests() -> None:
    root = Path(__file__).resolve().parents[2]
    source_root = root / "buildamericaindex"
    tests_root = root / "tests" / "buildamericaindex"

    missing: list[str] = []
    for source_path in sorted(source_root.rglob("*.py")):
        relative = source_path.relative_to(source_root)
        test_name = (
            "test_init.py"
            if source_path.name == "__init__.py"
            else f"test_{source_path.stem}.py"
        )
        expected = tests_root / relative.parent / test_name
        if not expected.exists():
            missing.append(str(expected.relative_to(root)))

    assert missing == []
