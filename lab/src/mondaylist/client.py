"""Collect visits from a hospital API that is slow, busy and sometimes down."""

from __future__ import annotations

import asyncio
import random
from collections.abc import Awaitable, Callable
from typing import Any

import httpx

RETRY = {429, 502, 503, 504}  # busy or briefly broken: worth another try


class CircuitOpen(RuntimeError):
    """Raised when we stop calling a service that keeps failing."""


class VisitClient:
    """Bearer-token auth, cursor pagination, backoff and a circuit breaker."""

    def __init__(
        self,
        http: httpx.AsyncClient,
        token: str,
        attempts: int = 4,
        trip_after: int = 3,
        sleep: Callable[[float], Awaitable[Any]] = asyncio.sleep,
    ) -> None:
        self.http, self.token = http, token
        self.attempts, self.trip_after, self.sleep = attempts, trip_after, sleep
        self.failures = 0

    async def _get(self, url: str, params: dict[str, str]) -> dict[str, Any]:
        if self.failures >= self.trip_after:
            raise CircuitOpen("the service failed repeatedly, so we stopped calling it")
        for attempt in range(self.attempts):
            reply = await self.http.get(
                url, params=params, headers={"Authorization": f"Bearer {self.token}"}
            )
            if reply.status_code not in RETRY:
                reply.raise_for_status()  # 401 or 404 will not fix itself
                self.failures = 0
                return reply.json()
            jitter = random.uniform(0, 2**attempt)  # nosec B311: spreads load, not a secret
            wait = float(reply.headers.get("Retry-After", 0)) or jitter
            await self.sleep(wait)  # 0-1 s, 0-2 s, 0-4 s ... with jitter
        self.failures += 1
        raise httpx.HTTPStatusError("still failing", request=reply.request, response=reply)

    async def visits(self, clinic: str) -> list[dict[str, Any]]:
        """Follow the cursor until the last page."""
        rows: list[dict[str, Any]] = []
        cursor = ""
        while True:
            page = await self._get("/v1/visits", {"clinic": clinic, "cursor": cursor})
            rows += page["items"]
            cursor = page.get("next_cursor") or ""
            if not cursor:
                return rows

    async def all_clinics(self, clinics: list[str], at_once: int = 3) -> list[dict[str, Any]]:
        """Ask several clinics at the same time, but not all of them at once."""
        gate = asyncio.Semaphore(at_once)

        async def one(clinic: str) -> list[dict[str, Any]]:
            async with gate:
                return await self.visits(clinic)

        pages = await asyncio.gather(*(one(c) for c in clinics))
        return [row for page in pages for row in page]
