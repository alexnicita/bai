from __future__ import annotations

import pytest

from buildamericaindex.government.energy import (
    EIAElectricityDataset,
    FERCInterconnectionDataset,
)


def test_energy_dataset_stubs_raise() -> None:
    with pytest.raises(NotImplementedError):
        EIAElectricityDataset().fetch_generation()

    with pytest.raises(NotImplementedError):
        FERCInterconnectionDataset().fetch_queue_metrics()
