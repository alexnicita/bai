from __future__ import annotations

from buildamericaindex.government.bps import CensusBPSDataset
from buildamericaindex.government.census import CensusPermitsDataset
from buildamericaindex.objects import PermitComparison, PermitRecord
from buildamericaindex.utils.utils import format_int, format_month


DEFAULT_STATE_NAMES = ("Texas", "California")
DEFAULT_CBSA_NAMES = (
    "Austin-Round Rock-San Marcos, TX",
    "San Francisco-Oakland-Fremont, CA",
)


class HousingPermitsPostBuilder:
    def __init__(self, source: CensusPermitsDataset | None = None) -> None:
        self.source = source or CensusBPSDataset()

    def state_comparison(
        self, year: int, month: int, names: tuple[str, str] = DEFAULT_STATE_NAMES
    ) -> PermitComparison:
        records = self.source.fetch_permits(year, month, "state", "current_month")
        left = find_record(records, names[0])
        right = find_record(records, names[1])
        return PermitComparison.from_records(left, right)

    def cbsa_comparison(
        self, year: int, month: int, names: tuple[str, str] = DEFAULT_CBSA_NAMES
    ) -> PermitComparison:
        records = self.source.fetch_permits(year, month, "cbsa", "current_month")
        left = find_record(records, names[0])
        right = find_record(records, names[1])
        return PermitComparison.from_records(left, right)

    def generate_housing_permits_post(self, year: int, month: int) -> str:
        state = self.state_comparison(year, month)
        cbsa = self.cbsa_comparison(year, month)
        month_label = format_month(year, month)

        return (
            f"In {month_label}, {state.left.name} authorized "
            f"{format_int(state.left.total_units)} new private housing units. "
            f"{state.right.name} authorized {format_int(state.right.total_units)}.\n\n"
            f"{_short_place_name(cbsa.left.name)} authorized "
            f"{format_int(cbsa.left.total_units)}. "
            f"{_short_place_name(cbsa.right.name)} authorized "
            f"{format_int(cbsa.right.total_units)}.\n\n"
            "Some places turn demand into doors. Others turn it into scarcity.\n\n"
            "Source: U.S. Census Building Permits Survey."
        )


def find_record(records: list[PermitRecord], name: str) -> PermitRecord:
    normalized = _normalize(name)
    for record in records:
        if _normalize(record.name) == normalized:
            return record
    raise ValueError(f"No permit record found for {name!r}")


def _normalize(value: str) -> str:
    return " ".join(value.strip().lower().split())


def _short_place_name(value: str) -> str:
    if value == "Austin-Round Rock-San Marcos, TX":
        return "Austin"
    if value == "San Francisco-Oakland-Fremont, CA":
        return "San Francisco-Oakland-Fremont"
    return value
