from __future__ import annotations

import runpy
import sys
from pathlib import Path

from typer.testing import CliRunner

from buildamericaindex.scripts.python import generate_sample_tweets


class FakeBuilder:
    def housing_permit_tweets(self, year: int, month: int):
        return [
            type(
                "Tweet",
                (),
                {"title": "Data", "text": "hello", "source_urls": (), "length": 5},
            )()
        ]


def test_generate_sample_tweets_prints_or_writes(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr(
        generate_sample_tweets, "GovernmentSampleTweetBuilder", FakeBuilder
    )
    monkeypatch.setattr(
        generate_sample_tweets,
        "render_sample_tweets_markdown",
        lambda tweets, year, month: f"markdown {year}-{month:02d}",
    )

    generate_sample_tweets.main(2026, 4, None)
    output = tmp_path / "tweets.md"
    generate_sample_tweets.main(2026, 4, output)

    assert output.read_text(encoding="utf-8") == "markdown 2026-04"


def test_generate_sample_tweets_cli_help() -> None:
    result = CliRunner().invoke(generate_sample_tweets.app, ["--help"])

    assert result.exit_code == 0
    assert "Usage:" in result.output
    assert "main" in result.output


def test_generate_sample_tweets_module_main_guard(monkeypatch) -> None:
    monkeypatch.setattr(sys, "argv", ["generate_sample_tweets.py", "--help"])

    try:
        runpy.run_path(Path(generate_sample_tweets.__file__), run_name="__main__")
    except SystemExit as exc:
        assert exc.code == 0
