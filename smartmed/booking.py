import datetime as dt
import uuid
from typing import Dict, List, Tuple

from .csv_store import (
    APPOINTMENTS_FILE,
    APPOINTMENTS_HEADERS,
    DOCTORS_FILE,
    DOCTORS_HEADERS,
    append_row,
    read_csv,
)
from .utils import generate_daily_slots, is_valid_date, is_valid_time
from .availability import list_blocked_slots, is_slot_blocked
from .csv_store import transactional_update


def _doctor_is_available(doctor_id: str) -> bool:
    doctors = read_csv(DOCTORS_FILE, DOCTORS_HEADERS)
    for d in doctors:
        if d.get("doctor_id", "") == doctor_id:
            return d.get("availability", "available").lower() == "available"
    return False


def list_available_slots(doctor_id: str, date: str) -> List[str]:
    if not is_valid_date(date):
        return []
    all_slots = generate_daily_slots()
    appts = read_csv(APPOINTMENTS_FILE, APPOINTMENTS_HEADERS)
    taken = set(
        a.get("time", "")
        for a in appts
        if a.get("doctor_id", "") == doctor_id and a.get("date", "") == date and a.get("status", "") != "Cancelled"
    )
    blocked = set(list_blocked_slots(doctor_id, date))
    return [s for s in all_slots if s not in taken and s not in blocked]


def book_appointment(
    patient_id: str,
    doctor_id: str,
    date: str,
    time_str: str,
    notes: str = "",
) -> Tuple[bool, str, Dict[str, str]]:
    if not patient_id or not doctor_id:
        return False, "Patient and doctor are required.", {}
    if not is_valid_date(date) or not is_valid_time(time_str):
        return False, "Invalid date or time format.", {}
    if not _doctor_is_available(doctor_id):
        return False, "Doctor is currently unavailable.", {}

    appts = read_csv(APPOINTMENTS_FILE, APPOINTMENTS_HEADERS)
    if is_slot_blocked(doctor_id, date, time_str):
        return False, "Doctor has blocked this time.", {}
    for a in appts:
        if (
            a.get("doctor_id", "") == doctor_id
            and a.get("date", "") == date
            and a.get("time", "") == time_str
            and a.get("status", "") != "Cancelled"
        ):
            return False, "This time slot is already booked.", {}

    appointment_id = str(uuid.uuid4())
    now = dt.datetime.utcnow().isoformat()
    new_row = {
        "appointment_id": appointment_id,
        "patient_id": patient_id,
        "doctor_id": doctor_id,
        "date": date,
        "time": time_str,
        "status": "Confirmed",
        "created_at": now,
        "notes": notes.strip(),
    }
    # Transactional check-and-append to avoid race duplicates
    def updater(rows: List[Dict[str, str]]):
        for a in rows:
            if (
                a.get("doctor_id", "") == doctor_id
                and a.get("date", "") == date
                and a.get("time", "") == time_str
                and a.get("status", "") != "Cancelled"
            ):
                return False, None, "This time slot is already booked."
        rows.append({k: new_row.get(k, "") for k in APPOINTMENTS_HEADERS})
        return True, rows, None

    ok, err = transactional_update(APPOINTMENTS_FILE, APPOINTMENTS_HEADERS, updater)
    if ok:
        return True, "Appointment booked.", new_row
    return False, err or "Failed to save appointment.", {}


