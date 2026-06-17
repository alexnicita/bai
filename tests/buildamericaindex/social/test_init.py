from __future__ import annotations

import buildamericaindex.social as social


def test_social_package_imports() -> None:
    assert social.__doc__ == "Social datasource implementations."
