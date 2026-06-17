from __future__ import annotations

from pathlib import Path

import httpx
import pandas as pd
import pytest

from buildamericaindex.government import bps
from buildamericaindex.government.bps import CensusBPSDataset


def test_census_monthly_urls() -> None:
    client = CensusBPSDataset(cache_dir="/tmp/bai-test-cache")

    assert (
        client.state_monthly_url(2026, 4)
        == "https://www.census.gov/construction/bps/xls/statemonthly_202604.xls"
    )
    assert (
        client.cbsa_monthly_url(2026, 4)
        == "https://www.census.gov/construction/bps/xls/cbsamonthly_202604.xls"
    )


def test_parse_state_units_current_month() -> None:
    client = CensusBPSDataset(cache_dir="/tmp/bai-test-cache")
    frame = pd.DataFrame(
        [
            ["New Privately Owned Housing Units Authorized"],
            ["Texas", 16572, 13098, 648, 176, 2650, 99, None, 65718, 48328],
            ["California", 9015, 5868, 352, 57, 2738, 112, None, 37072, 19535],
        ]
    )

    records = client._parse_state_units(
        frame,
        "https://example.com/state.xls",
        2026,
        4,
        "current_month",
    )

    texas = client.find_by_name(records, "Texas")
    california = client.find_by_name(records, "California")
    assert texas.total_units == 16572
    assert texas.units_5_plus == 2650
    assert california.total_units == 9015
    assert california.structures_5_plus == 112


def test_parse_state_units_year_to_date_and_skips_bad_rows() -> None:
    client = CensusBPSDataset(cache_dir="/tmp/bai-test-cache")
    frame = pd.DataFrame(
        [
            ["Header", None, None, None, None, None, None, None, "Total"],
            ["Texas", 1, 2, 3, 4, 5, 6, None, 65718, 48328, 1806, 606, 14978, 500],
            ["Bad", 1, 2, 3, 4, 5, 6, None, "not numeric"],
            [None],
        ]
    )

    records = client._parse_state_units(
        frame,
        "https://example.com/state.xls",
        2026,
        4,
        "year_to_date",
    )

    assert len(records) == 1
    texas = records[0]
    assert texas.total_units == 65718
    assert texas.units_1 == 48328
    assert texas.structures_5_plus == 500


def test_parse_cbsa_units_current_month() -> None:
    client = CensusBPSDataset(cache_dir="/tmp/bai-test-cache")
    frame = pd.DataFrame(
        [
            ["CSA", "CBSA", "Name"],
            [
                999,
                12420,
                "Austin-Round Rock-San Marcos, TX",
                4,
                1511,
                1386,
                72,
                17,
                36,
                1,
                None,
                6730,
            ],
            [
                488,
                41860,
                "San Francisco-Oakland-Fremont, CA",
                2,
                843,
                210,
                16,
                0,
                617,
                13,
                None,
                2308,
            ],
        ]
    )

    records = client._parse_cbsa_units(
        frame,
        "https://example.com/cbsa.xls",
        2026,
        4,
        "current_month",
    )

    austin = client.find_by_name(records, "Austin-Round Rock-San Marcos, TX")
    sf = client.find_by_name(records, "San Francisco-Oakland-Fremont, CA")
    assert austin.code == "12420"
    assert austin.total_units == 1511
    assert sf.total_units == 843
    assert sf.units_5_plus == 617


def test_parse_cbsa_units_year_to_date() -> None:
    client = CensusBPSDataset(cache_dir="/tmp/bai-test-cache")
    frame = pd.DataFrame(
        [
            [
                999,
                12420,
                "Austin-Round Rock-San Marcos, TX",
                4,
                1511,
                1386,
                72,
                17,
                36,
                1,
                None,
                6730,
                5337,
                154,
                37,
                1202,
                12,
            ]
        ]
    )

    records = client._parse_cbsa_units(
        frame,
        "https://example.com/cbsa.xls",
        2026,
        4,
        "year_to_date",
    )

    austin = records[0]
    assert austin.total_units == 6730
    assert austin.units_5_plus == 1202
    assert austin.structures_5_plus == 12


def test_fetch_permits_dispatches_state_and_cbsa(monkeypatch, tmp_path) -> None:
    client = CensusBPSDataset(cache_dir=tmp_path)
    calls: list[tuple[str, str]] = []

    monkeypatch.setattr(
        client,
        "_download_workbook",
        lambda source_url, year, month, geography: Path(f"{geography}.xls"),
    )
    monkeypatch.setattr(
        client,
        "_read_sheet",
        lambda workbook_path, sheet_name: (
            pd.DataFrame([["Texas", 1, 0, 0, 0, 0, 0]])
            if calls.append((str(workbook_path), sheet_name)) is None
            else pd.DataFrame()
        ),
    )
    monkeypatch.setattr(
        client,
        "_parse_state_units",
        lambda frame, source_url, year, month, period: [
            _record("state", "Texas", year, month, period, source_url)
        ],
    )
    monkeypatch.setattr(
        client,
        "_parse_cbsa_units",
        lambda frame, source_url, year, month, period: [
            _record(
                "cbsa",
                "Austin-Round Rock-San Marcos, TX",
                year,
                month,
                period,
                source_url,
            )
        ],
    )

    state_records = client.fetch_permits(2026, 4, "states", "monthly")
    cbsa_records = client.fetch_permits(2026, 4, "metro", "ytd")

    assert state_records[0].name == "Texas"
    assert cbsa_records[0].period == "year_to_date"
    assert calls == [("state.xls", "State Units"), ("cbsa.xls", "MSA Units")]


def test_download_workbook_uses_cache_and_clients(monkeypatch, tmp_path) -> None:
    cached_client = CensusBPSDataset(cache_dir=tmp_path)
    cached_path = tmp_path / "state_202604.xls"
    cached_path.write_bytes(b"cached")

    assert (
        cached_client._download_workbook(
            "https://example.com/state.xls", 2026, 4, "state"
        )
        == cached_path
    )

    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, content=b"downloaded")

    http_client = httpx.Client(transport=httpx.MockTransport(handler))
    client = CensusBPSDataset(cache_dir=tmp_path / "http", http_client=http_client)

    downloaded = client._download_workbook(
        "https://example.com/cbsa.xls", 2026, 4, "cbsa"
    )

    assert downloaded.read_bytes() == b"downloaded"
    assert requests[0].headers["user-agent"] == "BuildAmericaIndex/0.1"

    class FakeContextClient:
        def __init__(self, timeout: float, headers: dict[str, str]) -> None:
            self.timeout = timeout
            self.headers = headers

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb) -> None:
            return None

        def get(self, source_url: str):
            return httpx.Response(
                200,
                content=b"context",
                request=httpx.Request("GET", source_url),
            )

    monkeypatch.setattr(bps.httpx, "Client", FakeContextClient)
    context_client = CensusBPSDataset(cache_dir=tmp_path / "context")

    assert (
        context_client._download_workbook(
            "https://example.com/state.xls", 2026, 5, "state"
        ).read_bytes()
        == b"context"
    )


def test_read_sheet_delegates_to_pandas(monkeypatch, tmp_path) -> None:
    client = CensusBPSDataset(cache_dir=tmp_path)
    workbook_path = tmp_path / "book.xls"
    workbook_path.write_bytes(b"not really excel")

    def fake_read_excel(path, sheet_name, header, engine):
        assert path == workbook_path
        assert sheet_name == "State Units"
        assert header is None
        assert engine == "xlrd"
        return pd.DataFrame([["Texas", 1]])

    monkeypatch.setattr(bps.pd, "read_excel", fake_read_excel)

    assert client._read_sheet(workbook_path, "State Units").iloc[0, 0] == "Texas"


def test_normalizers_and_helpers_handle_invalid_values() -> None:
    row = pd.Series(["name", None, "bad", float("nan")])

    assert bps.normalize_geography("CBSA") == "cbsa"
    assert bps.normalize_period("year-to-date") == "year_to_date"
    assert bps._cell(row, 99) is None
    assert bps._cell_int(row, 3) == 0
    assert bps._clean_string("  Austin   TX ") == "Austin TX"
    assert bps._clean_string(None) == ""
    assert bps._looks_like_numeric_row(row, 2) is False

    with pytest.raises(ValueError):
        bps.normalize_geography("county")
    with pytest.raises(ValueError):
        bps.normalize_period("quarter")
    with pytest.raises(ValueError):
        CensusBPSDataset.find_by_name([], "Texas")


def _record(
    geography_type: str,
    name: str,
    year: int,
    month: int,
    period: str,
    source_url: str,
):
    return bps.PermitRecord(
        source_url=source_url,
        geography_type=geography_type,
        name=name,
        year=year,
        month=month,
        survey_date=f"{year}{month:02d}",
        period=period,
        total_units=1,
        units_1=0,
        units_2=0,
        units_3_4=0,
        units_5_plus=0,
        structures_5_plus=0,
    )
