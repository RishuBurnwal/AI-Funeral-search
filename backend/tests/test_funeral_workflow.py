from fastapi.testclient import TestClient

from app.scheduler import jobs as scheduler_jobs


def test_funeral_order_triggers_queue(client: TestClient) -> None:
    payload = {
        "first_name": "John",
        "last_name": "Smith",
        "city": "Austin",
        "state": "TX",
        "zip": "73301",
        "phone": "555-0100",
        "location_type": "Funeral Home",
        "funeral_home_name": "Peace Chapel",
    }

    response = client.post("/api/orders", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "QUEUED"

    queue_response = client.get("/api/queue")
    assert queue_response.status_code == 200
    queue = queue_response.json()
    assert len(queue) == 1

    task = queue[0]["task"]
    assert task["first_name"] == "John"
    assert task["last_name"] == "Smith"
    assert task["city"] == "Austin"
    assert task["state"] == "TX"
    assert task["funeral_home_name"] == "Peace Chapel"


def test_non_funeral_requires_delivery_address(client: TestClient) -> None:
    payload = {
        "first_name": "Mary",
        "last_name": "Lane",
        "city": "Denver",
        "state": "CO",
        "zip": "80014",
        "phone": "555-0199",
        "location_type": "Residence",
    }

    response = client.post("/api/orders", json=payload)

    assert response.status_code == 422


def test_non_funeral_order_does_not_queue(client: TestClient) -> None:
    payload = {
        "first_name": "Mary",
        "last_name": "Lane",
        "city": "Denver",
        "state": "CO",
        "zip": "80014",
        "phone": "555-0199",
        "location_type": "Residence",
        "delivery_address": "12 Cherry St",
    }

    response = client.post("/api/orders", json=payload)

    assert response.status_code == 201
    assert response.json()["status"] == "PENDING"

    queue_response = client.get("/api/queue")
    assert queue_response.status_code == 200
    assert queue_response.json() == []


def test_queue_trigger_marks_found(monkeypatch, client: TestClient) -> None:
    payload = {
        "first_name": "Rita",
        "last_name": "Cole",
        "city": "Dallas",
        "state": "TX",
        "zip": "75001",
        "phone": "555-1111",
        "location_type": "Church",
    }
    client.post("/api/orders", json=payload)

    monkeypatch.setattr(
        scheduler_jobs.orchestrator,
        "search_funeral_event",
        lambda order: {
            "found": True,
            "data": {
                "name": f"{order.first_name} {order.last_name}",
                "source_link": "https://legacy.com/example",
                "viewing_visitation": "Tue 5:00 PM",
                "funeral_memorial_service": "Wed 11:00 AM",
                "graveside_burial": "Oak Hill",
                "funeral_home_name": "Hope Church",
                "address": "1 Main St",
                "city": order.city,
                "state": order.state,
                "date_time": "2026-03-19T11:00:00",
                "notes": None,
            },
        },
    )

    trigger = client.post("/api/queue/trigger")
    assert trigger.status_code == 200
    summary = trigger.json()
    assert summary["processed_tasks"] == 1
    assert summary["found"] == 1

    orders = client.get("/api/orders").json()
    assert orders[0]["status"] == "FOUND"


def test_queue_trigger_marks_not_found_after_retries(monkeypatch, client: TestClient) -> None:
    payload = {
        "first_name": "Rita",
        "last_name": "Cole",
        "city": "Dallas",
        "state": "TX",
        "zip": "75001",
        "phone": "555-1111",
        "location_type": "Church",
    }
    client.post("/api/orders", json=payload)

    monkeypatch.setattr(
        scheduler_jobs.orchestrator,
        "search_funeral_event",
        lambda order: {"found": False, "data": {"name": f"{order.first_name} {order.last_name}"}},
    )

    trigger = client.post("/api/queue/trigger")
    assert trigger.status_code == 200
    summary = trigger.json()
    assert summary["processed_tasks"] == 1
    assert summary["not_found"] == 1
    assert summary["deferred_for_retry"] == 0

    queue = client.get("/api/queue").json()
    assert queue[0]["order"]["status"] == "NOT_FOUND"
    assert queue[0]["task"]["retry_count"] == 3
