from __future__ import annotations

from fastapi import FastAPI, Query

from buildamericaindex.application.posts import HousingPermitsPostBuilder
from buildamericaindex.government.bps import CensusBPSDataset

app = FastAPI(title="Build America Index")


@app.get("/")
def read_root():
    return {"name": "Build America Index", "status": "ok"}


@app.get("/health")
def read_health():
    return {"status": "ok"}


@app.get("/permits/post")
def read_permits_post(
    year: int = Query(..., ge=2000),
    month: int = Query(..., ge=1, le=12),
):
    builder = HousingPermitsPostBuilder(CensusBPSDataset())
    return {"post": builder.generate_housing_permits_post(year, month)}
