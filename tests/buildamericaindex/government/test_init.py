from __future__ import annotations

import buildamericaindex.government as government


def test_government_exports() -> None:
    assert government.CensusBPSDataset is government.CensusBPSClient
    assert "CensusPermitsDataset" in government.__all__
