from typing import Any

from fastapi.testclient import TestClient


def posting(**overrides: Any) -> dict[str, Any]:
    return {
        "source": "example-board",
        "source_id": "1001",
        "url": "https://jobs.example.com/view/1001",
        "title": "Backend Engineer",
        "company": "Acme",
        "company_url": "https://jobs.example.com/company/acme",
        "location": "Tel Aviv, Israel",
        "apply_url": "https://careers.acme.test/jobs/42",
        "tags": ["Full-time", "Hybrid"],
        "description": "Build APIs with Python and PostgreSQL.",
        "attributes": {"applicants": "28"},
        "seen_at": "2026-12-01T10:00:00Z",
        **overrides,
    }


def test_health(client: TestClient) -> None:
    assert client.get("/health").json() == {"status": "ok"}


def test_create_then_get(client: TestClient) -> None:
    res = client.post("/postings", json=posting())
    assert res.status_code == 201
    body = res.json()
    assert body["id"] == 1
    assert body["tags"] == ["Full-time", "Hybrid"]
    assert body["first_seen_at"] == body["last_seen_at"] == "2026-12-01T10:00:00Z"

    assert client.get(f"/postings/{body['id']}").json() == body


def test_resubmit_updates_same_posting(client: TestClient) -> None:
    client.post("/postings", json=posting())
    res = client.post(
        "/postings",
        json=posting(
            title="Senior Backend Engineer",
            location=None,  # null keeps the stored value
            description="",  # empty keeps the stored value
            attributes={"reposted": True},
            seen_at="2026-12-05T08:00:00Z",
        ),
    )
    assert res.status_code == 200
    body = res.json()
    assert body["id"] == 1
    assert body["title"] == "Senior Backend Engineer"
    assert body["location"] == "Tel Aviv, Israel"
    assert body["description"] == "Build APIs with Python and PostgreSQL."
    assert body["attributes"] == {"applicants": "28", "reposted": True}
    assert body["first_seen_at"] == "2026-12-01T10:00:00Z"
    assert body["last_seen_at"] == "2026-12-05T08:00:00Z"


def test_older_sighting_extends_first_seen(client: TestClient) -> None:
    client.post("/postings", json=posting(seen_at="2026-12-05T08:00:00Z"))
    body = client.post("/postings", json=posting(seen_at="2026-11-20T08:00:00Z")).json()
    assert body["first_seen_at"] == "2026-11-20T08:00:00Z"
    assert body["last_seen_at"] == "2026-12-05T08:00:00Z"


def test_same_source_id_on_other_source_is_separate(client: TestClient) -> None:
    client.post("/postings", json=posting())
    res = client.post("/postings", json=posting(source="other-board"))
    assert res.status_code == 201
    assert res.json()["id"] == 2


def test_list_filters(client: TestClient) -> None:
    client.post("/postings", json=posting(source_id="1", title="Backend Engineer", company="Acme"))
    client.post("/postings", json=posting(source_id="2", title="Data Engineer", company="Globex"))
    client.post("/postings", json=posting(source_id="3", title="Backend Lead", company="Globex Corp"))

    titles = lambda **params: [p["title"] for p in client.get("/postings", params=params).json()]  # noqa: E731
    assert sorted(titles()) == ["Backend Engineer", "Backend Lead", "Data Engineer"]
    assert sorted(titles(company="globex")) == ["Backend Lead", "Data Engineer"]
    assert titles(q="backend", company="globex") == ["Backend Lead"]
    assert titles(q="100%") == []  # wildcards in user input are escaped
    assert len(titles(limit=1)) == 1


def test_get_missing_is_404(client: TestClient) -> None:
    assert client.get("/postings/999").status_code == 404


def test_validation(client: TestClient) -> None:
    assert client.post("/postings", json=posting(url="not-a-url")).status_code == 422
    assert client.post("/postings", json=posting(title="")).status_code == 422
    assert client.post("/postings", json=posting(source="Has Spaces")).status_code == 422
    assert client.post("/postings", json=posting(seen_at="2026-12-01T10:00:00")).status_code == 422  # naive
    assert client.post("/postings", json={**posting(), "unknown": 1}).status_code == 422
