import datetime as dt
from typing import List
import re


DEFAULT_SLOT_MINUTES = 30
WORK_START_HOUR = 9
WORK_END_HOUR = 17


def parse_date(date_str: str) -> dt.date:
    return dt.datetime.strptime(date_str, "%Y-%m-%d").date()


def parse_time(time_str: str) -> dt.time:
    return dt.datetime.strptime(time_str, "%H:%M").time()


def is_valid_date(date_str: str) -> bool:
    try:
        parse_date(date_str)
        return True
    except Exception:
        return False


def is_valid_time(time_str: str) -> bool:
    # Strict HH:MM with zero-padding
    if not re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", time_str or ""):
        return False
    try:
        parse_time(time_str)
        return True
    except Exception:
        return False


def generate_daily_slots(slot_minutes: int = DEFAULT_SLOT_MINUTES) -> List[str]:
    slots: List[str] = []
    current = dt.datetime(2000, 1, 1, WORK_START_HOUR, 0)
    end = dt.datetime(2000, 1, 1, WORK_END_HOUR, 0)
    while current < end:
        slots.append(current.strftime("%H:%M"))
        current += dt.timedelta(minutes=slot_minutes)
    return slots


