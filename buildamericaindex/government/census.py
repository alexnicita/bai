from __future__ import annotations

from typing import Protocol

from buildamericaindex.government.government import GovernmentDataset
from buildamericaindex.objects import PermitRecord


class CensusDataset(GovernmentDataset, Protocol):
    """Base contract for U.S. Census Bureau dataset implementations."""

    agency_name: str = "U.S. Census Bureau"


class CensusPermitsDataset(CensusDataset, Protocol):
    """Census datasets that expose building-permit records."""

    def fetch_permits(
        self, year: int, month: int, geography: str, period: str = "current_month"
    ) -> list[PermitRecord]:
        """Fetch normalized building-permit records."""


class CensusPopulationEstimatesDataset(CensusDataset):
    """Example extension point for Census population estimates.

    A real implementation would likely wrap Census API endpoints for annual
    population estimates and return a dedicated Pydantic model under
    `buildamericaindex.objects`.
    """

    dataset_name = "Population Estimates Program"
    agency_name = "U.S. Census Bureau"
    base_url = "https://api.census.gov/data"

    def fetch_population_estimates(self, year: int, geography: str):
        raise NotImplementedError(
            "Census population estimates are not implemented yet. "
            "Add typed population models and map Census API responses here."
        )


class CensusACSProfileDataset(CensusDataset):
    """Example extension point for ACS profile tables.

    This is intentionally a stub so future work can add strongly typed ACS
    models instead of mixing ACS rows into the permits model.
    """

    dataset_name = "American Community Survey Profile"
    agency_name = "U.S. Census Bureau"
    base_url = "https://api.census.gov/data"

    def fetch_profile(self, year: int, geography: str, variables: list[str]):
        raise NotImplementedError(
            "ACS profile fetching is not implemented yet. "
            "Add an ACS object model and variable mapping before using this."
        )
