"""A small web service that shares the list with other systems."""

from __future__ import annotations

import os
from functools import lru_cache
from typing import Annotated

import jwt
from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field
from sqlalchemy import Engine, text

from .store import connect

app = FastAPI(title="Monday list", version="1.0.0")
bearer = HTTPBearer()


class Risk(BaseModel):
    """What the caller is promised to receive."""

    patient_id: str
    risk: float = Field(ge=0)


class Page(BaseModel):
    items: list[Risk]
    next_cursor: str | None


@lru_cache
def engine_for(url: str) -> Engine:
    """Open one connection pool per address and reuse it."""
    return connect(url)


def database() -> Engine:
    return engine_for(os.environ["DATABASE_URL"])


def reader(token: Annotated[HTTPAuthorizationCredentials, Depends(bearer)]) -> str:
    """Accept only a signed, unexpired token made for this service."""
    try:
        claims = jwt.decode(
            token.credentials,
            os.environ["JWT_SECRET"],
            algorithms=["HS256"],
            audience="monday-list",
            options={"require": ["exp", "sub"]},
        )
    except jwt.InvalidTokenError as err:
        raise HTTPException(401, "invalid or expired token") from err
    return claims["sub"]


@app.get("/health/live")
def live() -> dict[str, str]:
    return {"status": "alive"}


@app.get("/health/ready")
def ready(db: Annotated[Engine, Depends(database)]) -> dict[str, str]:
    with db.connect() as link:
        link.execute(text("SELECT 1"))
    return {"status": "ready"}


@app.get("/v1/risks/{run_date}")
def risks(
    run_date: str,
    db: Annotated[Engine, Depends(database)],
    user: Annotated[str, Depends(reader)],
    cursor: str = "",
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
) -> Page:
    """Return one page, in patient order. The cursor is the last ID you saw."""
    sql = text(
        "SELECT patient_id, risk FROM risk_score "
        "WHERE run_date = :d AND patient_id > :c ORDER BY patient_id LIMIT :n"
    )
    with db.connect() as link:
        rows = link.execute(sql, {"d": run_date, "c": cursor, "n": limit + 1}).all()
    items = [Risk(patient_id=r.patient_id, risk=r.risk) for r in rows[:limit]]
    return Page(items=items, next_cursor=items[-1].patient_id if len(rows) > limit else None)
