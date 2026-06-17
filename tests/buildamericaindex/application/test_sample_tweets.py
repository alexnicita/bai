from __future__ import annotations

import pytest

from buildamericaindex.application import sample_tweets
from buildamericaindex.application.sample_tweets import (
    GovernmentSampleTweetBuilder,
    render_sample_tweets_markdown,
)
from buildamericaindex.objects import PermitRecord


class FakeGovernmentDataSource:
    def fetch_permits(
        self, year: int, month: int, geography: str, period: str = "current_month"
    ) -> list[PermitRecord]:
        values = {
            ("state", "current_month"): [
                ("Texas", 16572, 13098, 648, 176, 2650),
                ("California", 9015, 5868, 352, 57, 2738),
            ],
            ("state", "year_to_date"): [
                ("Texas", 65718, 48328, 1806, 606, 14978),
                ("California", 37072, 19535, 1574, 343, 15620),
            ],
            ("cbsa", "current_month"): [
                ("Austin-Round Rock-San Marcos, TX", 1511, 1386, 72, 17, 36),
                ("San Francisco-Oakland-Fremont, CA", 843, 210, 16, 0, 617),
                ("San Diego-Chula Vista-Carlsbad, CA", 1018, 271, 102, 30, 615),
            ],
            ("cbsa", "year_to_date"): [
                ("Austin-Round Rock-San Marcos, TX", 6730, 5337, 154, 37, 1202),
                ("San Francisco-Oakland-Fremont, CA", 2308, 907, 42, 20, 1339),
            ],
        }
        return [
            _record(geography, name, total, u1, u2, u34, u5, year, month, period)
            for name, total, u1, u2, u34, u5 in values[(geography, period)]
        ]


def test_housing_permit_tweets_match_sample_document_data() -> None:
    builder = GovernmentSampleTweetBuilder(FakeGovernmentDataSource())

    tweets = builder.housing_permit_tweets(year=2026, month=4)

    assert len(tweets) == 3
    assert tweets[0].title == "Data"
    assert tweets[1].title == "Satire"
    assert tweets[2].title == "Philosophy"
    assert "Texas authorized 16,572" in tweets[0].text
    assert "California authorized 9,015" in tweets[0].text
    assert "Austin authorized 1,511" in tweets[0].text
    assert "San Francisco, Oakland, and Berkeley authorized 843" in tweets[0].text
    assert "San Diego authorized 1,018" in tweets[1].text
    assert "The future has been delegated to committee." in tweets[1].text
    assert "America is not a museum." in tweets[2].text


def test_render_sample_tweets_markdown_includes_sources() -> None:
    builder = GovernmentSampleTweetBuilder(FakeGovernmentDataSource())
    tweets = builder.housing_permit_tweets(year=2026, month=4)

    markdown = render_sample_tweets_markdown(tweets, year=2026, month=4)

    assert "# Government-Data Sample Tweets" in markdown
    assert "April 2026" in markdown
    assert "https://example.com/state.xls" in markdown
    assert "https://example.com/cbsa.xls" in markdown


def test_sample_tweet_builder_default_source_can_be_patched(monkeypatch) -> None:
    monkeypatch.setattr(sample_tweets, "CensusBPSDataset", FakeGovernmentDataSource)

    tweets = GovernmentSampleTweetBuilder().housing_permit_tweets(2026, 4)

    assert tweets[0].source_urls == (
        "https://example.com/state.xls",
        "https://example.com/cbsa.xls",
    )


def test_sample_tweet_helpers_raise_and_dedupe_sources() -> None:
    record = _record("state", "Texas", 1, 0, 0, 0, 0, 2026, 4, "current_month")

    assert sample_tweets._source_urls(record, record) == (
        "https://example.com/state.xls",
    )
    assert sample_tweets._normalize("  San   Diego ") == "san diego"
    assert sample_tweets._short_month_label(2026, 4) == "April"
    with pytest.raises(ValueError, match="No permit record"):
        sample_tweets.find_record([], "Texas")


def _record(
    geography_type: str,
    name: str,
    total_units: int,
    units_1: int,
    units_2: int,
    units_3_4: int,
    units_5_plus: int,
    year: int,
    month: int,
    period: str,
) -> PermitRecord:
    source_url = (
        "https://example.com/state.xls"
        if geography_type == "state"
        else "https://example.com/cbsa.xls"
    )
    return PermitRecord(
        source_url=source_url,
        geography_type=geography_type,
        name=name,
        year=year,
        month=month,
        survey_date=f"{year}{month:02d}",
        period=period,
        total_units=total_units,
        units_1=units_1,
        units_2=units_2,
        units_3_4=units_3_4,
        units_5_plus=units_5_plus,
        structures_5_plus=0,
    )
