from __future__ import annotations

from typing import Protocol


class GovernmentDataset(Protocol):
    """Base contract for any public-sector dataset wrapper."""

    @property
    def dataset_name(self) -> str:
        """Human-readable dataset name."""

    @property
    def agency_name(self) -> str:
        """Agency or office publishing the dataset."""

    @property
    def base_url(self) -> str:
        """Dataset landing page or API base URL."""


class UnsupportedGovernmentDataset(GovernmentDataset):
    """Clear extension scaffold for datasets that are not implemented yet."""

    dataset_name = "Unsupported government dataset"
    agency_name = "Unknown agency"
    base_url = ""

    def fetch(self, *args, **kwargs):
        raise NotImplementedError(
            "Implement a dataset-specific fetch method before using this dataset."
        )
