from __future__ import annotations

import buildamericaindex.scripts as scripts


def test_scripts_package_imports() -> None:
    assert scripts.__doc__ == "Package-local operational scripts."
