from __future__ import annotations

from typing import Protocol

from buildamericaindex.objects import XPost


class SocialDataSource(Protocol):
    def search_recent(self, query: str, max_results: int = 25) -> list[XPost]:
        """Fetch recent social posts matching a query."""

    def user_posts(self, user_id: str, max_results: int = 25) -> list[XPost]:
        """Fetch recent posts authored by one user."""
