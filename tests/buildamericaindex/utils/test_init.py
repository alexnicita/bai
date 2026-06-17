from __future__ import annotations

import buildamericaindex.utils as utils


def test_utils_package_imports() -> None:
    assert utils.__doc__ == "Utility objects and helpers."
