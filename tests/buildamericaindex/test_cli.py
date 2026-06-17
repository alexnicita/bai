from __future__ import annotations

import runpy
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
import typer

from buildamericaindex import cli
from buildamericaindex.objects import PermitRecord, TopicSummary, XPost


class FakeBPSDataset:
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

    @staticmethod
    def find_by_name(records: list[PermitRecord], name: str) -> PermitRecord:
        for record in records:
            if record.name == name:
                return record
        raise ValueError(name)


class FakePostBuilder:
    def generate_housing_permits_post(self, year: int, month: int) -> str:
        return f"post for {year}-{month:02d}"


class FakeTweetBuilder:
    def housing_permit_tweets(self, year: int, month: int):
        return []


class FakeXClient:
    def __init__(
        self, posts: list[XPost] | None = None, error: Exception | None = None
    ):
        self.posts = posts or [XPost(id="1", text="Build more.", author_username="bai")]
        self.error = error

    def search_recent(self, query: str, max_results: int) -> list[XPost]:
        if self.error:
            raise self.error
        return self.posts[:max_results]


class FakeAnalyzer:
    def analyze_posts(self, posts: list[XPost], issue: str) -> TopicSummary:
        return TopicSummary(
            issue=issue,
            post_count=len(posts),
            average_sentiment=0.5,
            top_topics=["housing"],
            posts=[],
        )


def test_compare_commands_print_tables(monkeypatch, capsys) -> None:
    monkeypatch.setattr(cli, "CensusBPSDataset", FakeBPSDataset)

    cli.compare_states(SimpleNamespace(args=["California"]), 2026, 4, "Texas")
    cli.compare_cbsas(
        SimpleNamespace(args=["San Francisco-Oakland-Fremont, CA"]),
        2026,
        4,
        "Austin-Round Rock-San Marcos, TX",
    )

    output = capsys.readouterr().out
    assert "Texas" in output
    assert "Difference:" in output
    assert "1.79x" in output


def test_post_and_sample_tweets_commands(monkeypatch, capsys) -> None:
    monkeypatch.setattr(cli, "HousingPermitsPostBuilder", FakePostBuilder)
    monkeypatch.setattr(cli, "GovernmentSampleTweetBuilder", FakeTweetBuilder)
    monkeypatch.setattr(
        cli,
        "render_sample_tweets_markdown",
        lambda tweets, year, month: f"tweets {year}-{month:02d}",
    )

    cli.permits_post(2026, 4)
    cli.permits_sample_tweets(2026, 4)

    output = capsys.readouterr().out
    assert "post for 2026-04" in output
    assert "tweets 2026-04" in output


def test_listen_x_error_and_skip_analyze(monkeypatch, capsys) -> None:
    monkeypatch.setattr(
        cli, "XClient", lambda: FakeXClient(error=ValueError("missing"))
    )

    with pytest.raises(typer.Exit) as exc:
        cli.listen_x("housing", 25)

    assert exc.value.exit_code == 1
    assert "missing" in capsys.readouterr().out

    monkeypatch.setattr(cli, "XClient", lambda: FakeXClient())
    cli.listen_x("housing", 1, analyze=False)
    assert "Build more." in capsys.readouterr().out


def test_listen_x_sentiment_branches(monkeypatch, capsys) -> None:
    monkeypatch.setattr(cli, "XClient", lambda: FakeXClient())
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    cli.listen_x("housing", 1, analyze=True)
    assert "sentiment skipped" in capsys.readouterr().out

    monkeypatch.setenv("OPENAI_API_KEY", "test")
    monkeypatch.setattr(cli, "OpenAISentimentAnalyzer", lambda: FakeAnalyzer())
    cli.listen_x("housing", 1, issue="housing abundance", analyze=True)
    assert '"post_count": 1' in capsys.readouterr().out


def test_two_values_validation() -> None:
    assert cli._two_values("Texas", ["California"], "--states") == (
        "Texas",
        "California",
    )

    with pytest.raises(typer.BadParameter):
        cli._two_values(None, [], "--states")


def test_cli_module_main_guard(monkeypatch) -> None:
    monkeypatch.setattr(sys, "argv", ["buildamericaindex.cli", "--help"])

    try:
        runpy.run_path(Path(cli.__file__), run_name="__main__")
    except SystemExit as exc:
        assert exc.code == 0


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
