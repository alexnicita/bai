from __future__ import annotations

import pytest
from pydantic import ValidationError

from buildamericaindex.objects.permits import PermitComparison, PermitRecord


def test_permit_record_and_comparison_validation() -> None:
    left = _record("Texas", 10)
    right = _record("California", 5)
    comparison = PermitComparison.from_records(left, right)

    assert comparison.difference == 5
    assert comparison.ratio == 2.0
    assert PermitComparison.from_records(left, _record("Zero", 0)).ratio is None

    with pytest.raises(ValidationError):
        PermitRecord(**{**left.model_dump(), "geography_type": "county"})
    with pytest.raises(ValidationError):
        PermitComparison(**comparison.model_dump(), extra=True)


def _record(name: str, total_units: int) -> PermitRecord:
    return PermitRecord(
        source_url="https://example.com/source.xls",
        geography_type="state",
        name=name,
        year=2026,
        month=4,
        survey_date="202604",
        period="current_month",
        total_units=total_units,
        units_1=0,
        units_2=0,
        units_3_4=0,
        units_5_plus=0,
    )
