from datetime import date

import pytest
from httpx import AsyncClient

from app.stats import current_streak

pytestmark = pytest.mark.anyio

ENTRY = {
    "source": "openai._client.OpenAI",
    "takeaway": "The HTTP transport is created lazily",
    "minutes": 25,
    "read_on": "2026-12-12",
}


async def test_create_then_read(client: AsyncClient) -> None:
    created = await client.post("/entries", json=ENTRY)
    assert created.status_code == 201

    response = await client.get(f"/entries/{created.json()['id']}")
    assert response.status_code == 200
    assert response.json() == {"id": created.json()["id"], **ENTRY}


async def test_rejects_wrong_api_key(client: AsyncClient) -> None:
    response = await client.get("/entries", headers={"X-API-Key": "wrong"})
    assert response.status_code == 401


async def test_health_is_public_and_tagged(client: AsyncClient) -> None:
    del client.headers["X-API-Key"]
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.headers["X-Request-ID"]


async def test_same_source_same_day_conflicts(client: AsyncClient) -> None:
    await client.post("/entries", json=ENTRY)
    response = await client.post("/entries", json=ENTRY)
    assert response.status_code == 409


async def test_patch_changes_only_sent_fields(client: AsyncClient) -> None:
    created = (await client.post("/entries", json=ENTRY)).json()
    response = await client.patch(f"/entries/{created['id']}", json={"minutes": 40})
    assert response.json() == {**created, "minutes": 40}


async def test_patch_rejects_null(client: AsyncClient) -> None:
    created = (await client.post("/entries", json=ENTRY)).json()
    response = await client.patch(f"/entries/{created['id']}", json={"minutes": None})
    assert response.status_code == 422


async def test_delete(client: AsyncClient) -> None:
    created = (await client.post("/entries", json=ENTRY)).json()
    assert (await client.delete(f"/entries/{created['id']}")).status_code == 204
    assert (await client.get(f"/entries/{created['id']}")).status_code == 404


async def test_filter_by_source(client: AsyncClient) -> None:
    await client.post("/entries", json=ENTRY)
    await client.post("/entries", json={**ENTRY, "source": "httpx"})
    response = await client.get("/entries", params={"source": "openai"})
    assert [entry["source"] for entry in response.json()] == [ENTRY["source"]]


async def test_stats(client: AsyncClient) -> None:
    await client.post("/entries", json={**ENTRY, "read_on": date.today().isoformat()})
    response = await client.get("/entries/stats")
    assert response.json() == {"sessions": 1, "total_minutes": 25, "current_streak": 1}


@pytest.mark.parametrize(
    ("days", "expected"),
    [
        ([], 0),
        ([date(2026, 12, 12)], 1),
        ([date(2026, 12, 11), date(2026, 12, 10)], 2),
        ([date(2026, 12, 12), date(2026, 12, 10)], 1),
        ([date(2026, 12, 10)], 0),
    ],
)
def test_current_streak(days: list[date], expected: int) -> None:
    assert current_streak(days, today=date(2026, 12, 12)) == expected
