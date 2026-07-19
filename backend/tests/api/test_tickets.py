from fastapi.testclient import (
    TestClient,
)


def create_billing_ticket(
    client: TestClient,
) -> dict[str, object]:
    response = client.post(
        "/tickets",
        json={
            "title": ("Charged twice for subscription"),
            "description": ("My credit card was charged twice this month."),
        },
    )

    assert response.status_code == 201

    return response.json()


def test_create_and_get_ticket(
    client: TestClient,
) -> None:
    created_ticket = create_billing_ticket(client)

    ticket_id = created_ticket["id"]

    assert created_ticket["category"] == "Billing"

    assert created_ticket["priority"] == "high"

    response = client.get(f"/tickets/{ticket_id}")

    assert response.status_code == 200
    assert response.json()["id"] == ticket_id


def test_list_tickets_returns_pagination(
    client: TestClient,
) -> None:
    create_billing_ticket(client)

    response = client.get("/tickets?page=1&page_size=5")

    assert response.status_code == 200

    body = response.json()

    assert body["total"] == 1
    assert body["page"] == 1
    assert body["page_size"] == 5
    assert body["pages"] == 1
    assert len(body["items"]) == 1


def test_update_ticket_status(
    client: TestClient,
) -> None:
    ticket = create_billing_ticket(client)

    response = client.patch(
        (f"/tickets/{ticket['id']}/status"),
        json={"status": "resolved"},
    )

    assert response.status_code == 200

    assert response.json()["status"] == "resolved"


def test_missing_ticket_returns_standard_error(
    client: TestClient,
) -> None:
    response = client.get(
        "/tickets/999999",
        headers={"X-Request-ID": ("pytest-missing-ticket")},
    )

    assert response.status_code == 404

    assert response.json() == {
        "error": {
            "code": "not_found",
            "message": "Ticket not found",
            "request_id": ("pytest-missing-ticket"),
        }
    }


def test_invalid_ticket_returns_validation_error(
    client: TestClient,
) -> None:
    response = client.post(
        "/tickets",
        json={
            "title": "x",
            "description": "short",
        },
        headers={"X-Request-ID": ("pytest-invalid-ticket")},
    )

    assert response.status_code == 422

    error = response.json()["error"]

    assert error["code"] == "validation_error"

    assert error["request_id"] == "pytest-invalid-ticket"

    assert len(error["details"]) >= 1


def test_delete_ticket(
    client: TestClient,
) -> None:
    ticket = create_billing_ticket(client)

    ticket_id = ticket["id"]

    delete_response = client.delete(f"/tickets/{ticket_id}")

    assert delete_response.status_code == 204

    get_response = client.get(f"/tickets/{ticket_id}")

    assert get_response.status_code == 404
