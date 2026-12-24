import asyncio
import time

import httpx
import jwt
import pytest
from fastapi.testclient import TestClient

from mondaylist import service
from mondaylist.client import CircuitOpen, VisitClient
from mondaylist.pipeline import run

SECRET = "test-secret-test-secret-test-secret"


def hospital(handler, waits=None, **kwargs):
    async def fake_sleep(seconds):
        if waits is not None:
            waits.append(seconds)

    http = httpx.AsyncClient(transport=httpx.MockTransport(handler), base_url="http://h")
    return VisitClient(http, "t0ken", sleep=fake_sleep, **kwargs)


def test_follows_every_page_with_the_token():
    pages = {"": {"items": [{"id": 1}], "next_cursor": "p2"}, "p2": {"items": [{"id": 2}]}}

    def handler(request):
        assert request.headers["Authorization"] == "Bearer t0ken"
        return httpx.Response(200, json=pages[request.url.params["cursor"]])

    assert asyncio.run(hospital(handler).visits("north")) == [{"id": 1}, {"id": 2}]


def test_clinics_are_asked_together_and_all_rows_arrive():
    def handler(request):
        return httpx.Response(200, json={"items": [request.url.params["clinic"]]})

    names = ["north", "south", "east", "west"]
    assert asyncio.run(hospital(handler).all_clinics(names)) == names


def test_waits_as_told_then_succeeds():
    replies = [
        httpx.Response(429, headers={"Retry-After": "7"}),
        httpx.Response(503),
        httpx.Response(200, json={"items": []}),
    ]
    waits = []
    asyncio.run(hospital(lambda _: replies.pop(0), waits).visits("north"))
    assert waits[0] == 7 and 0 <= waits[1] <= 2


def test_a_wrong_token_is_not_retried():
    calls = []

    def handler(request):
        calls.append(1)
        return httpx.Response(401)

    with pytest.raises(httpx.HTTPStatusError):
        asyncio.run(hospital(handler).visits("north"))
    assert len(calls) == 1


def test_circuit_opens_after_repeated_failure():
    client = hospital(lambda _: httpx.Response(503), trip_after=2)

    async def story():
        for _ in range(2):
            with pytest.raises(httpx.HTTPStatusError):
                await client.visits("north")
        with pytest.raises(CircuitOpen):
            await client.visits("north")

    asyncio.run(story())


@pytest.fixture
def web(settings, training, make_today, monkeypatch):
    run(settings, "2027-01-04", training, make_today())
    monkeypatch.setenv("DATABASE_URL", settings.database_url)
    monkeypatch.setenv("JWT_SECRET", SECRET)
    return TestClient(service.app)


def token(life=60):
    claims = {"sub": "nurse", "aud": "monday-list", "exp": time.time() + life}
    return {"Authorization": f"Bearer {jwt.encode(claims, SECRET, 'HS256')}"}


def test_pages_cover_everyone_once(web):
    seen, cursor = [], ""
    while cursor is not None:
        params = {"limit": 25, "cursor": cursor}
        page = web.get("/v1/risks/2027-01-04", params=params, headers=token()).json()
        seen += [i["patient_id"] for i in page["items"]]
        cursor = page["next_cursor"]
    assert len(seen) == len(set(seen)) == 60


@pytest.mark.parametrize("headers", [{}, token(life=-60)])
def test_no_valid_token_no_data(web, headers):
    assert web.get("/v1/risks/2027-01-04", headers=headers).status_code in (401, 403)


def test_health(web):
    assert web.get("/health/live").status_code == web.get("/health/ready").status_code == 200
