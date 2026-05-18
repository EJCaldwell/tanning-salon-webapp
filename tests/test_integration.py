from src import models


def test_full_booking_purchase_completion_workflow(client):
    service_response = client.post(
        "/services/",
        json={
            "name": "UV Tanning",
            "category": "TANNING_UV",
            "duration_minutes": 20,
            "price_per_session": 25.0,
        },
    )
    assert service_response.status_code == 200
    service_id = service_response.json()["id"]

    plan_response = client.post(
        "/plans/",
        json={
            "service_id": service_id,
            "name": "5 Pack",
            "credits": 5,
            "price": 100.0,
        },
    )
    assert plan_response.status_code == 200
    plan_id = plan_response.json()["id"]

    client_response = client.post(
        "/clients/",
        json={"name": "John Doe", "phone": "1234567890"},
    )
    assert client_response.status_code == 200
    client_id = client_response.json()["id"]

    purchase_response = client.post(
        f"/clients/{client_id}/purchase",
        json={"plan_id": plan_id},
    )
    assert purchase_response.status_code == 200
    assert purchase_response.json()["balance"] == 5

    appointment_response = client.post(
        "/appointments/",
        json={
            "service_id": service_id,
            "start_time": "2026-05-06T10:00:00",
            "client_name": "John Doe",
            "client_phone": "1234567890",
            "is_walk_in": False,
        },
    )
    assert appointment_response.status_code == 200
    appointment_id = appointment_response.json()["id"]
    assert appointment_response.json()["end_time"] == "2026-05-06T10:20:00"

    complete_response = client.patch(
        f"/appointments/{appointment_id}/status",
        json={"status": "COMPLETED"},
    )
    assert complete_response.status_code == 200
    assert complete_response.json()["status"] == models.AppointmentStatus.COMPLETED.value

    credits_response = client.get(f"/clients/{client_id}/credits")
    assert credits_response.status_code == 200
    assert credits_response.json()[0]["balance"] == 4


def test_appointments_cannot_overlap_same_service_category(client):
    service_response = client.post(
        "/services/",
        json={
            "name": "Spray Tan",
            "category": "TANNING_SPRAY",
            "duration_minutes": 30,
            "price_per_session": 35.0,
        },
    )
    assert service_response.status_code == 200
    service_id = service_response.json()["id"]

    first_response = client.post(
        "/appointments/",
        json={
            "service_id": service_id,
            "start_time": "2026-05-06T11:00:00",
            "client_name": "Jane Doe",
            "client_phone": "5551112222",
        },
    )
    assert first_response.status_code == 200

    overlapping_response = client.post(
        "/appointments/",
        json={
            "service_id": service_id,
            "start_time": "2026-05-06T11:15:00",
            "client_name": "Alex Doe",
            "client_phone": "5553334444",
        },
    )
    assert overlapping_response.status_code == 400
