"""Patient portal API: patients, free slots, and appointments (in memory)."""
import uuid
from datetime import date, datetime, time

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.observability import setup_observability

app = FastAPI(title="Patient Portal API", version="1.0.0")

setup_observability(app)
PATIENTS = {
    "P001": {"id": "P001", "name": "Ahmed Ben Salah", "phone": "20123456", "city": "Tunis"},
    "P002": {"id": "P002", "name": "Leila Trabelsi", "phone": "21123456", "city": "Ariana"},
    "P003": {"id": "P003", "name": "Mohamed Gharbi", "phone": "22123456", "city": "Sfax"},
}
DOCTORS = {"M001": "Dr Mansouri (Cardiology)", "M002": "Dr Jebali (General practice)"}
SLOT_HOURS = [time(9), time(10), time(11), time(14), time(15)]
APPOINTMENTS: dict[str, dict] = {}


class PatientUpdate(BaseModel):
    phone: str | None = None
    city: str | None = None


class AppointmentCreate(BaseModel):
    patient_id: str
    doctor_id: str
    start: datetime
    reason: str = "consultation"


def get_patient(patient_id: str) -> dict:
    if patient_id not in PATIENTS:
        raise HTTPException(404, "Patient not found")
    return PATIENTS[patient_id]


@app.get("/health")
def health():
    """Liveness and readiness probe used by Docker and Kubernetes."""
    return {"status": "ok"}


@app.get("/patients/{patient_id}")
def read_patient(patient_id: str):
    return get_patient(patient_id)


@app.put("/patients/{patient_id}")
def update_patient(patient_id: str, update: PatientUpdate):
    patient = get_patient(patient_id)
    patient.update(update.model_dump(exclude_none=True))
    return patient


@app.get("/slots")
def free_slots(doctor_id: str, day: date):
    if doctor_id not in DOCTORS:
        raise HTTPException(404, "Doctor not found")
    taken = {a["start"] for a in APPOINTMENTS.values() if a["doctor_id"] == doctor_id}
    slots = [datetime.combine(day, h) for h in SLOT_HOURS]
    return {"doctor_id": doctor_id, "free": [s.isoformat() for s in slots if s not in taken]}


@app.post("/appointments", status_code=201)
def create_appointment(data: AppointmentCreate):
    get_patient(data.patient_id)
    if data.doctor_id not in DOCTORS:
        raise HTTPException(404, "Doctor not found")
    if any(a["doctor_id"] == data.doctor_id and a["start"] == data.start
           for a in APPOINTMENTS.values()):
        raise HTTPException(409, "Slot already booked")
    appointment_id = f"APT-{uuid.uuid4().hex[:6]}"
    APPOINTMENTS[appointment_id] = {"id": appointment_id, **data.model_dump()}
    return APPOINTMENTS[appointment_id]


@app.get("/appointments/{appointment_id}")
def read_appointment(appointment_id: str):
    if appointment_id not in APPOINTMENTS:
        raise HTTPException(404, "Appointment not found")
    return APPOINTMENTS[appointment_id]


@app.get("/patients/{patient_id}/appointments")
def patient_appointments(patient_id: str):
    get_patient(patient_id)
    return [a for a in APPOINTMENTS.values() if a["patient_id"] == patient_id]


@app.delete("/appointments/{appointment_id}", status_code=204)
def delete_appointment(appointment_id: str):
    if APPOINTMENTS.pop(appointment_id, None) is None:
        raise HTTPException(404, "Appointment not found")