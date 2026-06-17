from __future__ import annotations

from buildamericaindex.connectors.interfaces import SocialDataSource
from buildamericaindex.objects import XPost


class FakeSocialDataSource:
    def search_recent(self, query: str, max_results: int = 25) -> list[XPost]:
        return [XPost(id="1", text=query)]

    def user_posts(self, user_id: str, max_results: int = 25) -> list[XPost]:
        return [XPost(id=user_id, text=str(max_results))]


def test_social_datasource_protocol() -> None:
    source: SocialDataSource = FakeSocialDataSource()

    assert source.search_recent("housing")[0].text == "housing"
    assert source.user_posts("42")[0].id == "42"
