from __future__ import annotations

from datetime import date

from buildamericaindex.application.posts import HousingPermitsPostBuilder
from buildamericaindex.government.bps import CensusBPSDataset
from buildamericaindex.llm.openai import OpenAISentimentAnalyzer
from buildamericaindex.social.x import XClient


class BuildAmericaScheduler:
    """Callable jobs intended for cron, GitHub Actions, or another scheduler."""

    def __init__(
        self,
        census: CensusBPSDataset | None = None,
        x_client: XClient | None = None,
        sentiment: OpenAISentimentAnalyzer | None = None,
    ) -> None:
        self.census = census or CensusBPSDataset()
        self.x_client = x_client or XClient()
        self.sentiment = sentiment

    def monthly_bps_pull(
        self, year: int | None = None, month: int | None = None
    ) -> str:
        today = date.today()
        target_year = year or today.year
        target_month = month or today.month
        builder = HousingPermitsPostBuilder(self.census)
        return builder.generate_housing_permits_post(target_year, target_month)

    def daily_x_listening(
        self,
        query: str = "housing permits OR YIMBY OR zoning",
        limit: int = 25,
        issue: str = "housing abundance",
    ):
        posts = self.x_client.search_recent(query=query, max_results=limit)
        analyzer = self.sentiment or OpenAISentimentAnalyzer()
        return analyzer.analyze_posts(posts, issue=issue)
