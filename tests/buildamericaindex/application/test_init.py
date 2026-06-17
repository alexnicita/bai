from __future__ import annotations

import buildamericaindex.application as application


def test_application_package_imports() -> None:
    assert application.__doc__ == "Application orchestration."
