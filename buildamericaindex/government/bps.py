from __future__ import annotations

import os
from pathlib import Path
from typing import Iterable

import httpx
import pandas as pd

from buildamericaindex.government.census import CensusPermitsDataset
from buildamericaindex.objects import PermitPeriod, PermitRecord
from buildamericaindex.utils.utils import normalize_name, repo_root


class CensusBPSDataset(CensusPermitsDataset):
    """Client for Census Building Permits Survey monthly workbooks."""

    dataset_name = "Building Permits Survey"
    agency_name = "U.S. Census Bureau"
    base_url = "https://www.census.gov/construction/bps"
    workbook_base_url = "https://www.census.gov/construction/bps/xls"

    STATE_SHEET = "State Units"
    CBSA_SHEET = "MSA Units"

    def __init__(
        self,
        cache_dir: str | Path | None = None,
        user_agent: str | None = None,
        timeout: float = 30.0,
        http_client: httpx.Client | None = None,
    ) -> None:
        self.cache_dir = Path(cache_dir or repo_root() / "data/raw/census_bps")
        self.user_agent = user_agent or os.getenv(
            "BAI_USER_AGENT", "BuildAmericaIndex/0.1"
        )
        self.timeout = timeout
        self.http_client = http_client

    def state_monthly_url(self, year: int, month: int) -> str:
        return f"{self.workbook_base_url}/statemonthly_{year}{month:02d}.xls"

    def cbsa_monthly_url(self, year: int, month: int) -> str:
        return f"{self.workbook_base_url}/cbsamonthly_{year}{month:02d}.xls"

    def fetch_permits(
        self, year: int, month: int, geography: str, period: str = "current_month"
    ) -> list[PermitRecord]:
        normalized_period = normalize_period(period)
        normalized_geography = normalize_geography(geography)

        if normalized_geography == "state":
            source_url = self.state_monthly_url(year, month)
            workbook_path = self._download_workbook(source_url, year, month, "state")
            frame = self._read_sheet(workbook_path, self.STATE_SHEET)
            return self._parse_state_units(
                frame, source_url, year, month, normalized_period
            )

        source_url = self.cbsa_monthly_url(year, month)
        workbook_path = self._download_workbook(source_url, year, month, "cbsa")
        frame = self._read_sheet(workbook_path, self.CBSA_SHEET)
        return self._parse_cbsa_units(frame, source_url, year, month, normalized_period)

    def _download_workbook(
        self, source_url: str, year: int, month: int, geography: str
    ) -> Path:
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        output_path = self.cache_dir / f"{geography}_{year}{month:02d}.xls"
        if output_path.exists() and output_path.stat().st_size:
            return output_path

        headers = {"User-Agent": self.user_agent}
        if self.http_client is None:
            with httpx.Client(timeout=self.timeout, headers=headers) as client:
                response = client.get(source_url)
        else:
            response = self.http_client.get(source_url, headers=headers)

        response.raise_for_status()
        output_path.write_bytes(response.content)
        return output_path

    def _read_sheet(self, workbook_path: Path, sheet_name: str) -> pd.DataFrame:
        return pd.read_excel(
            workbook_path, sheet_name=sheet_name, header=None, engine="xlrd"
        )

    def _parse_state_units(
        self,
        frame: pd.DataFrame,
        source_url: str,
        year: int,
        month: int,
        period: PermitPeriod,
    ) -> list[PermitRecord]:
        records: list[PermitRecord] = []
        cols = _state_columns(period)
        survey_date = f"{year}{month:02d}"

        for _, row in frame.iterrows():
            name = _clean_string(_cell(row, 0))
            if not name or not _looks_like_numeric_row(row, cols["total"]):
                continue

            records.append(
                PermitRecord(
                    source_url=source_url,
                    geography_type="state",
                    name=name,
                    code=None,
                    year=year,
                    month=month,
                    survey_date=survey_date,
                    period=period,
                    total_units=_cell_int(row, cols["total"]),
                    units_1=_cell_int(row, cols["units_1"]),
                    units_2=_cell_int(row, cols["units_2"]),
                    units_3_4=_cell_int(row, cols["units_3_4"]),
                    units_5_plus=_cell_int(row, cols["units_5_plus"]),
                    structures_5_plus=_cell_int(row, cols["structures_5_plus"]),
                )
            )

        return records

    def _parse_cbsa_units(
        self,
        frame: pd.DataFrame,
        source_url: str,
        year: int,
        month: int,
        period: PermitPeriod,
    ) -> list[PermitRecord]:
        records: list[PermitRecord] = []
        cols = _cbsa_columns(period)
        survey_date = f"{year}{month:02d}"

        for _, row in frame.iterrows():
            name = _clean_string(_cell(row, 2))
            if not name or not _looks_like_numeric_row(row, cols["total"]):
                continue

            records.append(
                PermitRecord(
                    source_url=source_url,
                    geography_type="cbsa",
                    name=name,
                    code=str(_cell_int(row, 1)),
                    year=year,
                    month=month,
                    survey_date=survey_date,
                    period=period,
                    total_units=_cell_int(row, cols["total"]),
                    units_1=_cell_int(row, cols["units_1"]),
                    units_2=_cell_int(row, cols["units_2"]),
                    units_3_4=_cell_int(row, cols["units_3_4"]),
                    units_5_plus=_cell_int(row, cols["units_5_plus"]),
                    structures_5_plus=_cell_int(row, cols["structures_5_plus"]),
                )
            )

        return records

    @staticmethod
    def find_by_name(records: Iterable[PermitRecord], name: str) -> PermitRecord:
        target = normalize_name(name)
        for record in records:
            if normalize_name(record.name) == target:
                return record
        raise ValueError(f"No permit record found for {name!r}")


def normalize_geography(value: str) -> str:
    normalized = normalize_name(value)
    if normalized in {"state", "states"}:
        return "state"
    if normalized in {"cbsa", "cbsas", "msa", "metro", "metros"}:
        return "cbsa"
    raise ValueError(f"Unsupported geography {value!r}; expected state or cbsa")


def normalize_period(value: str) -> PermitPeriod:
    normalized = normalize_name(value).replace("-", "_")
    if normalized in {"current", "current_month", "month", "monthly"}:
        return "current_month"
    if normalized in {"ytd", "year_to_date", "year to date"}:
        return "year_to_date"
    raise ValueError(
        f"Unsupported period {value!r}; expected current_month or year_to_date"
    )


def _state_columns(period: PermitPeriod) -> dict[str, int]:
    if period == "current_month":
        return {
            "total": 1,
            "units_1": 2,
            "units_2": 3,
            "units_3_4": 4,
            "units_5_plus": 5,
            "structures_5_plus": 6,
        }
    return {
        "total": 8,
        "units_1": 9,
        "units_2": 10,
        "units_3_4": 11,
        "units_5_plus": 12,
        "structures_5_plus": 13,
    }


def _cbsa_columns(period: PermitPeriod) -> dict[str, int]:
    if period == "current_month":
        return {
            "total": 4,
            "units_1": 5,
            "units_2": 6,
            "units_3_4": 7,
            "units_5_plus": 8,
            "structures_5_plus": 9,
        }
    return {
        "total": 11,
        "units_1": 12,
        "units_2": 13,
        "units_3_4": 14,
        "units_5_plus": 15,
        "structures_5_plus": 16,
    }


def _cell(row: pd.Series, index: int) -> object:
    if index >= len(row):
        return None
    return row.iloc[index]


def _cell_int(row: pd.Series, index: int) -> int:
    value = _cell(row, index)
    if pd.isna(value):
        return 0
    return int(float(value))


def _clean_string(value: object) -> str:
    if value is None or pd.isna(value):
        return ""
    return " ".join(str(value).split())


def _looks_like_numeric_row(row: pd.Series, total_col: int) -> bool:
    value = _cell(row, total_col)
    if value is None or pd.isna(value):
        return False
    try:
        float(value)
    except (TypeError, ValueError):
        return False
    return True


CensusBPSClient = CensusBPSDataset
