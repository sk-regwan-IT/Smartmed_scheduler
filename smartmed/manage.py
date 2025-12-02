from typing import Dict, List, Tuple

from .csv_store import APPOINTMENTS_FILE, APPOINTMENTS_HEADERS, read_csv, write_all
from .booking import _doctor_is_available
from .availability import is_slot_blocked
from .utils import is_valid_date, is_valid_time


VALID_STATUSES = {"Confirmed", "Completed", "Cancelled"}


def update_appointment_status(appointment_id: str, new_status: str) -> Tuple[bool, str]:
    if new_status not in VALID_STATUSES:
        return False, "Invalid status."
    appts = read_csv(APPOINTMENTS_FILE, APPOINTMENTS_HEADERS)
    found = False
    for a in appts:
        if a.get("appointment_id", "") == appointment_id:
            a["status"] = new_status
            found = True
            break
    if not found:
        return False, "Appointment not found."
    try:
        write_all(APPOINTMENTS_FILE, APPOINTMENTS_HEADERS, appts)
        return True, "Status updated."
    except Exception as e:
        return False, f"Failed to update: {e}"


def cancel_appointment_by_patient(patient_id: str, appointment_id: str) -> Tuple[bool, str]:
    appts = read_csv(APPOINTMENTS_FILE, APPOINTMENTS_HEADERS)
    changed = False
    for a in appts:
        if a.get("appointment_id", "") == appointment_id:
            if a.get("patient_id", "") != patient_id:
                return False, "You can only cancel your own appointments."
            if a.get("status", "") in ("Completed", "Cancelled"):
                return False, "Appointment already completed or cancelled."
            a["status"] = "Cancelled"
            changed = True
            break
    if not changed:
        return False, "Appointment not found."
    try:
        write_all(APPOINTMENTS_FILE, APPOINTMENTS_HEADERS, appts)
        return True, "Appointment cancelled."
    except Exception as e:
        return False, f"Failed to cancel: {e}"


def reschedule_appointment(
    user_id: str,
    role: str,
    appointment_id: str,
    new_date: str,
    new_time: str,
) -> Tuple[bool, str]:
    if not is_valid_date(new_date) or not is_valid_time(new_time):
        return False, "Invalid date or time."

    appts = read_csv(APPOINTMENTS_FILE, APPOINTMENTS_HEADERS)
    target = None
    for a in appts:
        if a.get("appointment_id", "") == appointment_id:
            target = a
            break
    if not target:
        return False, "Appointment not found."
    if role == "patient" and target.get("patient_id", "") != user_id:
        return False, "You can only reschedule your own appointments."
    if role == "doctor" and target.get("doctor_id", "") != user_id:
        return False, "You can only reschedule your own appointments."
    if target.get("status", "") in ("Completed", "Cancelled"):
        return False, "Cannot reschedule completed or cancelled appointments."

    doctor_id = target.get("doctor_id", "")
    if not _doctor_is_available(doctor_id):
        return False, "Doctor currently unavailable."
    if is_slot_blocked(doctor_id, new_date, new_time):
        return False, "Doctor has blocked this time."

    # Check conflicts
    for a in appts:
        if (
            a.get("doctor_id", "") == doctor_id
            and a.get("date", "") == new_date
            and a.get("time", "") == new_time
            and a.get("status", "") != "Cancelled"
            and a.get("appointment_id", "") != appointment_id
        ):
            return False, "Selected time is already booked."

    target["date"] = new_date
    target["time"] = new_time
    try:
        write_all(APPOINTMENTS_FILE, APPOINTMENTS_HEADERS, appts)
        return True, "Appointment rescheduled."
    except Exception as e:
        return False, f"Failed to reschedule: {e}"


