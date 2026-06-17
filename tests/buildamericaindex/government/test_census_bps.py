from __future__ import annotations

from buildamericaindex.government import census_bps


def test_census_bps_compatibility_exports() -> None:
    assert census_bps.CensusBPSClient is census_bps.CensusBPSDataset
    assert census_bps.normalize_geography("metros") == "cbsa"
    assert census_bps.normalize_period("monthly") == "current_month"
