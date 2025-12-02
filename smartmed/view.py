from typing import Dict, List

from .csv_store import (
    APPOINTMENTS_FILE,
    APPOINTMENTS_HEADERS,
    DOCTORS_FILE,
    DOCTORS_HEADERS,
    read_csv,
)


def list_doctors(specialty: str = "", location: str = "") -> List[Dict[str, str]]:
    doctors = read_csv(DOCTORS_FILE, DOCTORS_HEADERS)
    results: List[Dict[str, str]] = []
    for d in doctors:
        if specialty and d.get("specialty", "").lower() != specialty.lower():
            continue
        if location and d.get("location", "").lower() != location.lower():
            continue
        results.append(d)
    return results


def get_doctor_appointments(doctor_id: str) -> List[Dict[str, str]]:
    appts = read_csv(APPOINTMENTS_FILE, APPOINTMENTS_HEADERS)
    return [a for a in appts if a.get("doctor_id", "") == doctor_id]


def get_patient_appointments(patient_id: str) -> List[Dict[str, str]]:
    appts = read_csv(APPOINTMENTS_FILE, APPOINTMENTS_HEADERS)
    return [a for a in appts if a.get("patient_id", "") == patient_id]


