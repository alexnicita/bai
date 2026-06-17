from __future__ import annotations

from buildamericaindex.application import cron
from buildamericaindex.objects import PermitRecord, TopicSummary, XPost


class FakeCensus:
    def fetch_permits(
        self, year: int, month: int, geography: str, period: str = "current_month"
    ) -> list[PermitRecord]:
        if geography == "state":
            return [
                _record("state", "Texas", 1, year, month),
                _record("state", "California", 2, year, month),
            ]
        return [
            _record("cbsa", "Austin-Round Rock-San Marcos, TX", 3, year, month),
            _record("cbsa", "San Francisco-Oakland-Fremont, CA", 4, year, month),
        ]


class FakeXClient:
    def search_recent(self, query: str, max_results: int) -> list[XPost]:
        return [XPost(id="1", text=f"{query}:{max_results}")]


class FakeSentiment:
    def analyze_posts(self, posts: list[XPost], issue: str) -> TopicSummary:
        return TopicSummary(
            issue=issue,
            post_count=len(posts),
            average_sentiment=0.0,
            top_topics=[],
            posts=[],
        )


def test_scheduler_jobs_with_injected_dependencies() -> None:
    scheduler = cron.BuildAmericaScheduler(
        census=FakeCensus(), x_client=FakeXClient(), sentiment=FakeSentiment()
    )

    post = scheduler.monthly_bps_pull(2026, 4)
    summary = scheduler.daily_x_listening("housing", 5, "housing abundance")

    assert "April 2026" in post
    assert summary.post_count == 1


def test_scheduler_defaults_can_be_patched(monkeypatch) -> None:
    monkeypatch.setattr(cron, "CensusBPSDataset", FakeCensus)
    monkeypatch.setattr(cron, "XClient", FakeXClient)
    monkeypatch.setattr(cron, "OpenAISentimentAnalyzer", FakeSentiment)

    scheduler = cron.BuildAmericaScheduler()

    assert "Source: U.S. Census" in scheduler.monthly_bps_pull()
    assert scheduler.daily_x_listening().issue == "housing abundance"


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
