from __future__ import annotations

import pytest

from buildamericaindex.government import (
    CensusACSProfileDataset,
    CensusBPSDataset,
    CensusPopulationEstimatesDataset,
)
from buildamericaindex.government.energy import (
    EIAElectricityDataset,
    FERCInterconnectionDataset,
)
from buildamericaindex.government.infrastructure import USDOTProjectDataset


def test_census_bps_is_concrete_permits_dataset() -> None:
    dataset = CensusBPSDataset(cache_dir="/tmp/bai-test-cache")

    assert dataset.dataset_name == "Building Permits Survey"
    assert dataset.agency_name == "U.S. Census Bureau"
    assert dataset.state_monthly_url(2026, 4).endswith("statemonthly_202604.xls")


def test_census_extension_examples_raise_not_implemented() -> None:
    with pytest.raises(NotImplementedError):
        CensusPopulationEstimatesDataset().fetch_population_estimates(2026, "state")

    with pytest.raises(NotImplementedError):
        CensusACSProfileDataset().fetch_profile(2026, "state", ["DP05_0001E"])


def test_non_census_government_extension_examples_raise_not_implemented() -> None:
    with pytest.raises(NotImplementedError):
        EIAElectricityDataset().fetch_generation()

    with pytest.raises(NotImplementedError):
        FERCInterconnectionDataset().fetch_queue_metrics()

    with pytest.raises(NotImplementedError):
        USDOTProjectDataset().fetch_projects()
