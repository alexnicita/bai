from __future__ import annotations

import buildamericaindex.connectors as connectors


def test_connectors_package_imports() -> None:
    assert connectors.__doc__ == "Shared datasource interfaces."
