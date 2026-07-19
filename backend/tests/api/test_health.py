from fastapi.testclient import (
    TestClient,
)


def test_health_check(
    client: TestClient,
) -> None:
    response = client.get("/health")

    assert response.status_code == 200

    assert response.json() == {
        "status": "ok",
        "service": "supportiq-api",
    }

    assert response.headers.get("X-Request-ID")


def test_database_health_check_preserves_request_id(
    client: TestClient,
) -> None:
    response = client.get(
        "/health/database",
        headers={"X-Request-ID": ("pytest-health-database")},
    )

    assert response.status_code == 200

    assert response.json() == {
        "status": "ok",
        "database": "connected",
    }

    assert response.headers["X-Request-ID"] == "pytest-health-database"
