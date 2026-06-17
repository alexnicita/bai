from __future__ import annotations

import os
from typing import Any

import httpx

from buildamericaindex.connectors.interfaces import SocialDataSource
from buildamericaindex.objects import XPost


class XClient(SocialDataSource):
    BASE_URL = "https://api.x.com/2"

    def __init__(
        self,
        bearer_token: str | None = None,
        base_url: str | None = None,
        user_agent: str | None = None,
        timeout: float = 30.0,
        http_client: httpx.Client | None = None,
    ) -> None:
        self.bearer_token = bearer_token or os.getenv("X_BEARER_TOKEN")
        self.base_url = (base_url or self.BASE_URL).rstrip("/")
        self.user_agent = user_agent or os.getenv(
            "BAI_USER_AGENT", "BuildAmericaIndex/0.1"
        )
        self.timeout = timeout
        self.http_client = http_client

    def search_recent(self, query: str, max_results: int = 25) -> list[XPost]:
        return self._get_paginated(
            endpoint="/tweets/search/recent",
            params={
                "query": query,
                "tweet.fields": "created_at,author_id,public_metrics,lang,conversation_id",
                "expansions": "author_id",
                "user.fields": "username,name",
            },
            max_results=max_results,
        )

    def user_posts(self, user_id: str, max_results: int = 25) -> list[XPost]:
        return self._get_paginated(
            endpoint=f"/users/{user_id}/tweets",
            params={
                "tweet.fields": "created_at,author_id,public_metrics,lang,conversation_id",
                "expansions": "author_id",
                "user.fields": "username,name",
            },
            max_results=max_results,
        )

    def _get_paginated(
        self, endpoint: str, params: dict[str, Any], max_results: int
    ) -> list[XPost]:
        if not self.bearer_token:
            raise ValueError("X_BEARER_TOKEN is required to query X data")
        if max_results <= 0:
            return []

        posts: list[XPost] = []
        next_token: str | None = None

        while len(posts) < max_results:
            request_params = dict(params)
            request_params["max_results"] = min(100, max(10, max_results - len(posts)))
            if next_token:
                request_params["pagination_token"] = next_token

            payload = self._get_json(endpoint, request_params)
            posts.extend(_parse_posts(payload))
            next_token = payload.get("meta", {}).get("next_token")
            if not next_token:
                break

        return posts[:max_results]

    def _get_json(self, endpoint: str, params: dict[str, Any]) -> dict[str, Any]:
        url = f"{self.base_url}{endpoint}"
        headers = {
            "Authorization": f"Bearer {self.bearer_token}",
            "User-Agent": self.user_agent,
        }

        if self.http_client is None:
            with httpx.Client(timeout=self.timeout, headers=headers) as client:
                response = client.get(url, params=params)
        else:
            response = self.http_client.get(url, params=params, headers=headers)

        response.raise_for_status()
        return response.json()


def _parse_posts(payload: dict[str, Any]) -> list[XPost]:
    users = {
        user.get("id"): user
        for user in payload.get("includes", {}).get("users", [])
        if user.get("id")
    }

    posts: list[XPost] = []
    for item in payload.get("data", []) or []:
        author_id = item.get("author_id")
        username = None
        if author_id in users:
            username = users[author_id].get("username")
        url = f"https://x.com/{username}/status/{item.get('id')}" if username else None
        posts.append(
            XPost(
                id=str(item.get("id")),
                text=item.get("text", ""),
                author_id=author_id,
                author_username=username,
                created_at=item.get("created_at"),
                conversation_id=item.get("conversation_id"),
                lang=item.get("lang"),
                public_metrics=item.get("public_metrics") or {},
                url=url,
            )
        )
    return posts
