from __future__ import annotations

from pathlib import Path

import typer
from dotenv import load_dotenv
from rich.console import Console

from buildamericaindex.application.sample_tweets import (
    GovernmentSampleTweetBuilder,
    render_sample_tweets_markdown,
)

load_dotenv()

app = typer.Typer(help="Generate government-data-backed sample tweets.")
console = Console()


@app.command()
def main(
    year: int = typer.Option(2026, "--year"),
    month: int = typer.Option(4, "--month", min=1, max=12),
    output: Path | None = typer.Option(
        None,
        "--output",
        "-o",
        help="Optional markdown file to write.",
    ),
) -> None:
    builder = GovernmentSampleTweetBuilder()
    tweets = builder.housing_permit_tweets(year=year, month=month)
    markdown = render_sample_tweets_markdown(tweets, year=year, month=month)

    if output is not None:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(markdown, encoding="utf-8")
        console.print(f"Wrote {len(tweets)} sample tweets to {output}")
        return

    console.print(markdown)


if __name__ == "__main__":
    app()
