from __future__ import annotations

import pytest

from buildamericaindex.government.government import UnsupportedGovernmentDataset


def test_unsupported_government_dataset_raise_message() -> None:
    dataset = UnsupportedGovernmentDataset()

    assert dataset.dataset_name == "Unsupported government dataset"
    with pytest.raises(NotImplementedError, match="dataset-specific fetch"):
        dataset.fetch()
