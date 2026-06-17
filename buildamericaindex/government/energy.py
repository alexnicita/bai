from __future__ import annotations

from buildamericaindex.government.government import GovernmentDataset


class EIAElectricityDataset(GovernmentDataset):
    """Example extension point for EIA electricity data."""

    dataset_name = "EIA Electricity Data"
    agency_name = "U.S. Energy Information Administration"
    base_url = "https://api.eia.gov/v2"

    def fetch_generation(self, *args, **kwargs):
        raise NotImplementedError(
            "EIA generation fetching is not implemented yet. "
            "Add typed energy models and an EIA API client before using this."
        )


class FERCInterconnectionDataset(GovernmentDataset):
    """Example extension point for FERC interconnection or queue datasets."""

    dataset_name = "FERC interconnection data"
    agency_name = "Federal Energy Regulatory Commission"
    base_url = "https://www.ferc.gov"

    def fetch_queue_metrics(self, *args, **kwargs):
        raise NotImplementedError(
            "FERC queue metrics are not implemented yet. "
            "Define the source, schema, and typed return models first."
        )
