"""Backward-compatible import path for the Census BPS implementation."""

from buildamericaindex.government.bps import (
    CensusBPSClient,
    CensusBPSDataset,
    normalize_geography,
    normalize_period,
)

__all__ = [
    "CensusBPSClient",
    "CensusBPSDataset",
    "normalize_geography",
    "normalize_period",
]
