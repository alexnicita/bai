from __future__ import annotations

import pytest

from buildamericaindex.government.infrastructure import USDOTProjectDataset


def test_infrastructure_dataset_stub_raises() -> None:
    with pytest.raises(NotImplementedError, match="USDOT project fetching"):
        USDOTProjectDataset().fetch_projects()
