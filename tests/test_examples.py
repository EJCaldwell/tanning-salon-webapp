from datetime import datetime, timedelta


def create_example_service(client, name="Example UV", category="TANNING_UV", duration=30):
    response = client.post(
        "/services/",
        json={
            "name": name,
            "category": category,
            "duration_minutes": duration,
            "price_per_session": 30.0,
        },
    )
    assert response.status_code == 200
    return response.json()


def create_example_client(client, phone="5551234567"):
    response = client.post(
        "/clients/",
        json={"name": "Example Client", "phone": phone},
    )
    assert response.status_code == 200
    return response.json()


def test_create_client_requires_name_and_phone(client):
    response = client.post("/clients/", json={"name": "Missing Phone"})

    assert response.status_code == 422
    error_fields = {error["loc"][-1] for error in response.json()["detail"]}
    assert "phone" in error_fields


def test_create_plan_for_missing_service_returns_404(client):
    response = client.post(
        "/plans/",
        json={
            "service_id": "missing-service-id",
            "name": "Example 5 Pack",
            "credits": 5,
            "price": 125.0,
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Service not found"


def test_available_slots_exclude_an_existing_booking(client):
    service = create_example_service(client, duration=30)

    appointment_response = client.post(
        "/appointments/",
        json={
            "service_id": service["id"],
            "start_time": "2026-05-06T10:00:00",
            "client_name": "Booked Client",
            "client_phone": "5550001111",
        },
    )
    assert appointment_response.status_code == 200

    slots_response = client.get(
        "/appointments/available",
        params={"service_id": service["id"], "date": "2026-05-06"},
    )

    assert slots_response.status_code == 200
    start_times = {slot["start_time"] for slot in slots_response.json()}
    assert "2026-05-06T09:30:00" in start_times
    assert "2026-05-06T10:00:00" not in start_times
    assert "2026-05-06T10:30:00" in start_times


def test_monthly_plan_stays_unlimited_when_appointment_is_completed(client):
    service = create_example_service(client, duration=20)
    created_client = create_example_client(client)
    plan_response = client.post(
        "/plans/",
        json={
            "service_id": service["id"],
            "name": "Monthly Unlimited",
            "credits": -1,
            "price": 149.0,
        },
    )
    assert plan_response.status_code == 200

    purchase_response = client.post(
        f"/clients/{created_client['id']}/purchase",
        json={"plan_id": plan_response.json()["id"]},
    )
    assert purchase_response.status_code == 200
    assert purchase_response.json()["balance"] == -1
    assert purchase_response.json()["is_monthly"] is True
    expires_at = datetime.fromisoformat(purchase_response.json()["expires_at"])
    assert expires_at > datetime.utcnow() + timedelta(days=29)

    appointment_response = client.post(
        "/appointments/",
        json={
            "service_id": service["id"],
            "start_time": "2026-05-06T14:00:00",
            "client_name": "Example Client",
            "client_phone": "5551234567",
        },
    )
    assert appointment_response.status_code == 200

    complete_response = client.patch(
        f"/appointments/{appointment_response.json()['id']}/status",
        json={"status": "COMPLETED"},
    )
    assert complete_response.status_code == 200

    credits_response = client.get(f"/clients/{created_client['id']}/credits")
    assert credits_response.status_code == 200
    assert credits_response.json()[0]["balance"] == -1
    assert credits_response.json()[0]["is_monthly"] is True
