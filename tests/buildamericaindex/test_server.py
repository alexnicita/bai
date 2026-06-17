from __future__ import annotations

from fastapi.testclient import TestClient

from buildamericaindex import server


class FakePostBuilder:
    def __init__(self, source=None) -> None:
        self.source = source

    def generate_housing_permits_post(self, year: int, month: int) -> str:
        return f"server post {year}-{month:02d}"


def test_server_endpoints(monkeypatch) -> None:
    monkeypatch.setattr(server, "HousingPermitsPostBuilder", FakePostBuilder)
    client = TestClient(server.app)

    assert client.get("/").json() == {"name": "Build America Index", "status": "ok"}
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/permits/post?year=2026&month=4").json() == {
        "post": "server post 2026-04"
    }
