from __future__ import annotations

import pytest

from buildamericaindex.application import posts
from buildamericaindex.application.posts import HousingPermitsPostBuilder
from buildamericaindex.objects import PermitRecord


class FakeGovernmentDataSource:
    def fetch_permits(
        self, year: int, month: int, geography: str, period: str = "current_month"
    ) -> list[PermitRecord]:
        if geography == "state":
            return [
                _record("state", "Texas", 16572, year, month),
                _record("state", "California", 9015, year, month),
            ]
        return [
            _record("cbsa", "Austin-Round Rock-San Marcos, TX", 1511, year, month),
            _record("cbsa", "San Francisco-Oakland-Fremont, CA", 843, year, month),
        ]


def test_generate_housing_permits_post_includes_verified_numbers() -> None:
    builder = HousingPermitsPostBuilder(FakeGovernmentDataSource())

    post = builder.generate_housing_permits_post(2026, 4)

    assert "April 2026" in post
    assert "Texas authorized 16,572" in post
    assert "California authorized 9,015" in post
    assert "Austin authorized 1,511" in post
    assert "San Francisco-Oakland-Fremont authorized 843" in post
    assert "U.S. Census Building Permits Survey" in post


def test_post_builder_comparisons_and_helpers() -> None:
    builder = HousingPermitsPostBuilder(FakeGovernmentDataSource())

    state = builder.state_comparison(2026, 4)
    cbsa = builder.cbsa_comparison(2026, 4)

    assert state.difference == 7557
    assert round(cbsa.ratio or 0, 2) == 1.79
    assert posts._short_place_name("Other Metro, ZZ") == "Other Metro, ZZ"
    assert posts._normalize("  New   York ") == "new york"


def test_post_builder_default_source_can_be_patched(monkeypatch) -> None:
    monkeypatch.setattr(posts, "CensusBPSDataset", FakeGovernmentDataSource)

    builder = HousingPermitsPostBuilder()

    assert builder.source.fetch_permits(2026, 4, "state")[0].name == "Texas"


def test_find_record_raises_when_missing() -> None:
    with pytest.raises(ValueError, match="No permit record"):
        posts.find_record([], "Texas")


def _record(
    geography_type: str, name: str, total_units: int, year: int, month: int
) -> PermitRecord:
    return PermitRecord(
        source_url="https://example.com/source.xls",
        geography_type=geography_type,
        name=name,
        year=year,
        month=month,
        survey_date=f"{year}{month:02d}",
        period="current_month",
        total_units=total_units,
        units_1=0,
        units_2=0,
        units_3_4=0,
        units_5_plus=0,
        structures_5_plus=0,
    )
