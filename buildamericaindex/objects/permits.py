from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict


PermitPeriod = Literal["current_month", "year_to_date"]


class PermitRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source: str = "U.S. Census Building Permits Survey"
    source_url: str
    geography_type: Literal["state", "cbsa"]
    name: str
    code: str | None = None
    year: int
    month: int
    survey_date: str
    period: PermitPeriod
    total_units: int
    units_1: int
    units_2: int
    units_3_4: int
    units_5_plus: int
    structures_5_plus: int | None = None


class PermitComparison(BaseModel):
    model_config = ConfigDict(extra="forbid")

    left: PermitRecord
    right: PermitRecord
    difference: int
    ratio: float | None = None

    @classmethod
    def from_records(
        cls, left: PermitRecord, right: PermitRecord
    ) -> "PermitComparison":
        ratio = None
        if right.total_units:
            ratio = left.total_units / right.total_units
        return cls(
            left=left,
            right=right,
            difference=left.total_units - right.total_units,
            ratio=ratio,
        )
