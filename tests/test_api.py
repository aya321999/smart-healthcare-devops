import pytest
from fastapi.testclient import TestClient

from app.main import APPOINTMENTS, app

client = TestClient(app)
SLOT = "2030-01-15T09:00:00"


@pytest.fixture(autouse=True)
def clean_state():
    APPOINTMENTS.clear()


def book(**overrides):
    body = {"patient_id": "P001", "doctor_id": "M001", "start": SLOT}
    return client.post("/appointments", json={**body, **overrides})


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_read_patient_and_not_found():
    assert client.get("/patients/P001").json()["name"] == "Ahmed Ben Salah"
    assert client.get("/patients/P999").status_code == 404


def test_partial_update_changes_only_sent_fields():
    response = client.put("/patients/P002", json={"city": "Tunis"})
    assert response.json()["city"] == "Tunis"
    assert response.json()["phone"] == "21123456"


def test_free_slots_and_unknown_doctor():
    assert len(client.get("/slots", params={"doctor_id": "M001", "day": "2030-01-15"}).json()["free"]) == 5
    assert client.get("/slots", params={"doctor_id": "M999", "day": "2030-01-15"}).status_code == 404


def test_booking_removes_the_slot_and_rejects_a_double_booking():
    assert book().status_code == 201
    assert book(patient_id="P002").status_code == 409
    free = client.get("/slots", params={"doctor_id": "M001", "day": "2030-01-15"}).json()["free"]
    assert SLOT not in free


def test_booking_validation_errors():
    assert book(patient_id="P999").status_code == 404
    assert book(start="not-a-date").status_code == 422


def test_delete_appointment():
    appointment_id = book().json()["id"]
    assert client.delete(f"/appointments/{appointment_id}").status_code == 204
    assert client.get(f"/appointments/{appointment_id}").status_code == 404

def test_metrics_endpoint_exposes_request_counter():
    client.get("/patients/P001")
    assert "http_requests_total" in client.get("/metrics").text