from dataclasses import dataclass


@dataclass
class User:
    user_id: str
    role: str  # 'patient' or 'doctor'
    name: str
    email: str
    password_hash: str
    specialty: str = ""
    location: str = ""
    availability: str = "available"  # 'available' or 'unavailable'


@dataclass
class Doctor:
    doctor_id: str
    name: str
    specialty: str
    location: str
    availability: str = "available"


@dataclass
class Appointment:
    appointment_id: str
    patient_id: str
    doctor_id: str
    date: str  # YYYY-MM-DD
    time: str  # HH:MM
    status: str  # Confirmed | Completed | Cancelled
    created_at: str
    notes: str = ""


