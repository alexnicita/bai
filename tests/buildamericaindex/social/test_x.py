from __future__ import annotations

import httpx
import pytest

from buildamericaindex.social import x
from buildamericaindex.social.x import XClient


def test_x_recent_search_builds_request_and_paginates() -> None:
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(
                200,
                json={
                    "data": [
                        {
                            "id": "1",
                            "text": "Build more housing.",
                            "author_id": "10",
                            "public_metrics": {"like_count": 5},
                        }
                    ],
                    "includes": {"users": [{"id": "10", "username": "builder"}]},
                    "meta": {"next_token": "NEXT"},
                },
            )
        return httpx.Response(
            200,
            json={
                "data": [
                    {
                        "id": "2",
                        "text": "Permits are the bottleneck.",
                        "author_id": "11",
                    }
                ],
                "includes": {"users": [{"id": "11", "username": "permits"}]},
                "meta": {},
            },
        )

    http_client = httpx.Client(transport=httpx.MockTransport(handler))
    client = XClient(bearer_token="token", http_client=http_client)

    posts = client.search_recent("housing permits", max_results=2)

    assert len(posts) == 2
    assert posts[0].author_username == "builder"
    assert posts[0].url == "https://x.com/builder/status/1"
    assert requests[0].headers["authorization"] == "Bearer token"
    assert requests[0].url.params["query"] == "housing permits"
    assert requests[1].url.params["pagination_token"] == "NEXT"


def test_x_user_posts_and_limits() -> None:
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(
            200,
            json={
                "data": [{"id": "1", "text": "timeline", "author_id": "10"}],
                "includes": {"users": [{"id": "10", "username": "builder"}]},
                "meta": {},
            },
        )

    http_client = httpx.Client(transport=httpx.MockTransport(handler))
    client = XClient(bearer_token="token", http_client=http_client)

    assert client.user_posts("10", max_results=0) == []
    posts = client.user_posts("10", max_results=1)

    assert posts[0].text == "timeline"
    assert requests[0].url.path.endswith("/users/10/tweets")


def test_x_requires_bearer_token() -> None:
    with pytest.raises(ValueError, match="X_BEARER_TOKEN"):
        XClient(bearer_token="").search_recent("housing")


def test_x_get_json_uses_context_client(monkeypatch) -> None:
    class FakeContextClient:
        def __init__(self, timeout: float, headers: dict[str, str]) -> None:
            self.timeout = timeout
            self.headers = headers

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb) -> None:
            return None

        def get(self, url: str, params: dict):
            assert url == "https://api.x.com/2/test"
            assert params == {"a": "b"}
            return httpx.Response(
                200,
                json={"data": []},
                request=httpx.Request("GET", url),
            )

    monkeypatch.setattr(x.httpx, "Client", FakeContextClient)
    client = XClient(bearer_token="token")

    assert client._get_json("/test", {"a": "b"}) == {"data": []}


def test_parse_posts_handles_missing_includes() -> None:
    posts = x._parse_posts(
        {"data": [{"id": 123, "text": "No author metadata.", "author_id": "10"}]}
    )

    assert posts[0].id == "123"
    assert posts[0].author_username is None
    assert posts[0].url is None
    assert x._parse_posts({}) == []
