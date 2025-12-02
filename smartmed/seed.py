from .csv_store import (
    DOCTORS_FILE,
    DOCTORS_HEADERS,
    USERS_FILE,
    USERS_HEADERS,
    APPOINTMENTS_FILE,
    APPOINTMENTS_HEADERS,
    append_row,
    init_all_csvs,
    read_csv,
    write_all,
)
from .auth import hash_password


def seed_sample_doctors() -> bool:
    init_all_csvs()
    doctors = read_csv(DOCTORS_FILE, DOCTORS_HEADERS)
    if doctors:
        return False

    samples = [
        {
            "user_id": "doc-001",
            "role": "doctor",
            "name": "Dr. Alice Smith",
            "email": "alice.smith@example.com",
            "password_hash": hash_password("password123"),
            "specialty": "Cardiology",
            "location": "New York",
            "availability": "available",
        },
        {
            "user_id": "doc-002",
            "role": "doctor",
            "name": "Dr. Bob Johnson",
            "email": "bob.johnson@example.com",
            "password_hash": hash_password("password123"),
            "specialty": "Dermatology",
            "location": "San Francisco",
            "availability": "available",
        },
        {
            "user_id": "doc-003",
            "role": "doctor",
            "name": "Dr. Carol Nguyen",
            "email": "carol.nguyen@example.com",
            "password_hash": hash_password("password123"),
            "specialty": "Pediatrics",
            "location": "Chicago",
            "availability": "unavailable",
        },
    ]

    for s in samples:
        append_row(USERS_FILE, USERS_HEADERS, s)
        append_row(
            DOCTORS_FILE,
            DOCTORS_HEADERS,
            {
                "doctor_id": s["user_id"],
                "name": s["name"],
                "specialty": s["specialty"],
                "location": s["location"],
                "availability": s["availability"],
            },
        )
    return True


def seed_patients_and_appointments() -> bool:
    init_all_csvs()
    users = read_csv(USERS_FILE, USERS_HEADERS)
    appts = read_csv(APPOINTMENTS_FILE, APPOINTMENTS_HEADERS)
    changed = False

    patient_samples = [
        {
            "user_id": "pat-001",
            "role": "patient",
            "name": "John Doe",
            "email": "john.doe@example.com",
            "password_hash": hash_password("password123"),
            "specialty": "",
            "location": "",
            "availability": "available",
        },
        {
            "user_id": "pat-002",
            "role": "patient",
            "name": "Jane Miller",
            "email": "jane.miller@example.com",
            "password_hash": hash_password("password123"),
            "specialty": "",
            "location": "",
            "availability": "available",
        },
    ]

    existing_emails = {u.get("email", "").lower() for u in users}
    for p in patient_samples:
        if p["email"].lower() not in existing_emails:
            append_row(USERS_FILE, USERS_HEADERS, p)
            changed = True

    # If no appointments, create a couple using seeded doctors if present
    if not appts:
        sample_appts = [
            {
                "appointment_id": "appt-001",
                "patient_id": "pat-001",
                "doctor_id": "doc-001",
                "date": "2025-10-31",
                "time": "09:00",
                "status": "Confirmed",
                "created_at": "2025-10-30T00:00:00Z",
                "notes": "Initial consult",
            },
            {
                "appointment_id": "appt-002",
                "patient_id": "pat-002",
                "doctor_id": "doc-002",
                "date": "2025-10-31",
                "time": "10:00",
                "status": "Confirmed",
                "created_at": "2025-10-30T00:05:00Z",
                "notes": "Follow-up",
            },
        ]
        write_all(APPOINTMENTS_FILE, APPOINTMENTS_HEADERS, sample_appts)
        changed = True

    return changed


