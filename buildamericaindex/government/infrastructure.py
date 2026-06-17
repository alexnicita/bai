from __future__ import annotations

from buildamericaindex.government.government import GovernmentDataset


class USDOTProjectDataset(GovernmentDataset):
    """Example extension point for transportation and infrastructure projects."""

    dataset_name = "USDOT project data"
    agency_name = "U.S. Department of Transportation"
    base_url = "https://data.transportation.gov"

    def fetch_projects(self, *args, **kwargs):
        raise NotImplementedError(
            "USDOT project fetching is not implemented yet. "
            "Add a typed project model and Socrata/API implementation first."
        )
