import uuid
from typing import Dict, Optional, Tuple

import bcrypt

from .csv_store import (
    DOCTORS_FILE,
    DOCTORS_HEADERS,
    USERS_FILE,
    USERS_HEADERS,
    append_row,
    init_all_csvs,
    read_csv,
)


def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except Exception:
        return False


def register_user(
    name: str,
    email: str,
    password: str,
    role: str,
    specialty: str = "",
    location: str = "",
    availability: str = "available",
) -> Tuple[bool, str]:
    init_all_csvs()
    email_norm = email.strip().lower()
    users = read_csv(USERS_FILE, USERS_HEADERS)
    if any(u.get("email", "").lower() == email_norm for u in users):
        return False, "User with this email already exists."

    if role not in ("patient", "doctor"):
        return False, "Role must be 'patient' or 'doctor'."

    if role == "doctor" and (not specialty or not location):
        return False, "Doctors must provide specialty and location."

    user_id = str(uuid.uuid4())
    password_hash = hash_password(password)
    user_row: Dict[str, str] = {
        "user_id": user_id,
        "role": role,
        "name": name.strip(),
        "email": email_norm,
        "password_hash": password_hash,
        "specialty": specialty.strip(),
        "location": location.strip(),
        "availability": availability,
    }
    append_row(USERS_FILE, USERS_HEADERS, user_row)

    if role == "doctor":
        doctor_row = {
            "doctor_id": user_id,
            "name": name.strip(),
            "specialty": specialty.strip(),
            "location": location.strip(),
            "availability": availability,
        }
        append_row(DOCTORS_FILE, DOCTORS_HEADERS, doctor_row)

    return True, "Registration successful."


def login_user(email: str, password: str) -> Tuple[bool, str, Optional[Dict[str, str]]]:
    init_all_csvs()
    email_norm = email.strip().lower()
    users = read_csv(USERS_FILE, USERS_HEADERS)
    for u in users:
        if u.get("email", "").lower() == email_norm:
            if verify_password(password, u.get("password_hash", "")):
                return True, "Login successful.", u
            return False, "Invalid credentials.", None
    return False, "User not found.", None


