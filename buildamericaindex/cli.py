from __future__ import annotations

import os
from typing import Optional

import typer
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table

from buildamericaindex.application.posts import HousingPermitsPostBuilder
from buildamericaindex.application.sample_tweets import (
    GovernmentSampleTweetBuilder,
    render_sample_tweets_markdown,
)
from buildamericaindex.government.bps import CensusBPSDataset
from buildamericaindex.llm.openai import OpenAISentimentAnalyzer
from buildamericaindex.social.x import XClient
from buildamericaindex.objects import PermitComparison, PermitRecord, XPost
from buildamericaindex.utils.utils import format_int

load_dotenv()

CONTEXT_SETTINGS = {"allow_extra_args": True, "ignore_unknown_options": True}

console = Console()
app = typer.Typer(help="Build America Index command line interface.")
permits_app = typer.Typer(help="Census BPS housing-permit commands.")
app.add_typer(permits_app, name="permits")


@permits_app.command("compare-states", context_settings=CONTEXT_SETTINGS)
def compare_states(
    ctx: typer.Context,
    year: int = typer.Option(..., "--year"),
    month: int = typer.Option(..., "--month"),
    states: Optional[str] = typer.Option(None, "--states"),
) -> None:
    """Compare two state-level housing-permit totals."""
    left_name, right_name = _two_values(states, ctx.args, "--states")
    client = CensusBPSDataset()
    records = client.fetch_permits(year, month, "state", "current_month")
    comparison = PermitComparison.from_records(
        client.find_by_name(records, left_name),
        client.find_by_name(records, right_name),
    )
    _print_comparison(comparison)


@permits_app.command("compare-cbsas", context_settings=CONTEXT_SETTINGS)
def compare_cbsas(
    ctx: typer.Context,
    year: int = typer.Option(..., "--year"),
    month: int = typer.Option(..., "--month"),
    cbsas: Optional[str] = typer.Option(None, "--cbsas"),
) -> None:
    """Compare two CBSA-level housing-permit totals."""
    left_name, right_name = _two_values(cbsas, ctx.args, "--cbsas")
    client = CensusBPSDataset()
    records = client.fetch_permits(year, month, "cbsa", "current_month")
    comparison = PermitComparison.from_records(
        client.find_by_name(records, left_name),
        client.find_by_name(records, right_name),
    )
    _print_comparison(comparison)


@permits_app.command("post")
def permits_post(
    year: int = typer.Option(..., "--year"),
    month: int = typer.Option(..., "--month"),
) -> None:
    """Generate the default housing-permits X post draft."""
    builder = HousingPermitsPostBuilder()
    console.print(builder.generate_housing_permits_post(year, month))


@permits_app.command("sample-tweets")
def permits_sample_tweets(
    year: int = typer.Option(2026, "--year"),
    month: int = typer.Option(4, "--month", min=1, max=12),
) -> None:
    """Generate multiple government-data-backed sample tweets."""
    builder = GovernmentSampleTweetBuilder()
    tweets = builder.housing_permit_tweets(year=year, month=month)
    console.print(render_sample_tweets_markdown(tweets, year=year, month=month))


@app.command("listen-x")
def listen_x(
    query: str = typer.Option(..., "--query"),
    limit: int = typer.Option(25, "--limit"),
    issue: str = typer.Option("housing abundance", "--issue"),
    analyze: bool = typer.Option(True, "--analyze/--no-analyze"),
) -> None:
    """Pull recent X posts and optionally run OpenAI sentiment analysis."""
    try:
        posts = XClient().search_recent(query=query, max_results=limit)
    except ValueError as exc:
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(code=1) from exc

    _print_posts(posts)

    if not analyze:
        return

    if not os.getenv("OPENAI_API_KEY"):
        console.print("[yellow]OPENAI_API_KEY is not set; sentiment skipped.[/yellow]")
        return

    summary = OpenAISentimentAnalyzer().analyze_posts(posts, issue=issue)
    console.print(summary.model_dump_json(indent=2))


def _two_values(
    primary: str | None, extras: list[str], option_name: str
) -> tuple[str, str]:
    values: list[str] = []
    if primary:
        values.append(primary)
    values.extend(extras)
    if len(values) < 2:
        raise typer.BadParameter(f"{option_name} expects two values")
    return values[0], values[1]


def _print_comparison(comparison: PermitComparison) -> None:
    table = Table(title="Housing Units Authorized")
    table.add_column("Geography")
    table.add_column("Period")
    table.add_column("Units", justify="right")
    table.add_column("Source")

    for record in (comparison.left, comparison.right):
        table.add_row(
            record.name,
            f"{record.year}-{record.month:02d}",
            format_int(record.total_units),
            record.source,
        )

    console.print(table)
    ratio = f"{comparison.ratio:.2f}x" if comparison.ratio is not None else "n/a"
    console.print(
        f"Difference: {format_int(comparison.difference)} units; " f"ratio: {ratio}"
    )


def _print_posts(posts: list[XPost]) -> None:
    table = Table(title=f"Recent X Posts ({len(posts)})")
    table.add_column("ID")
    table.add_column("Author")
    table.add_column("Text")

    for post in posts:
        table.add_row(post.id, post.author_username or post.author_id or "", post.text)

    console.print(table)


if __name__ == "__main__":
    app()
