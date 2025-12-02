from typing import Dict, List, Tuple

from .csv_store import (
    DOCTOR_UNAVAIL_FILE,
    DOCTOR_UNAVAIL_HEADERS,
    append_row,
    read_csv,
    write_all,
    transactional_update,
)


def list_blocked_slots(doctor_id: str, date: str) -> List[str]:
    rows = read_csv(DOCTOR_UNAVAIL_FILE, DOCTOR_UNAVAIL_HEADERS)
    return [r.get("time", "") for r in rows if r.get("doctor_id", "") == doctor_id and r.get("date", "") == date]


def is_slot_blocked(doctor_id: str, date: str, time_str: str) -> bool:
    rows = read_csv(DOCTOR_UNAVAIL_FILE, DOCTOR_UNAVAIL_HEADERS)
    return any(
        r.get("doctor_id", "") == doctor_id and r.get("date", "") == date and r.get("time", "") == time_str
        for r in rows
    )


def block_slot(doctor_id: str, date: str, time_str: str) -> Tuple[bool, str]:
    # Transactional prevent-duplicate
    def updater(rows):
        for r in rows:
            if r.get("doctor_id", "") == doctor_id and r.get("date", "") == date and r.get("time", "") == time_str:
                return False, None, "Slot already blocked."
        rows.append({"doctor_id": doctor_id, "date": date, "time": time_str})
        return True, rows, None
    ok, err = transactional_update(DOCTOR_UNAVAIL_FILE, DOCTOR_UNAVAIL_HEADERS, updater)
    if ok:
        return True, "Slot blocked."
    return False, err or "Failed to block slot."


def unblock_slot(doctor_id: str, date: str, time_str: str) -> Tuple[bool, str]:
    rows = read_csv(DOCTOR_UNAVAIL_FILE, DOCTOR_UNAVAIL_HEADERS)
    new_rows = [r for r in rows if not (
        r.get("doctor_id", "") == doctor_id and r.get("date", "") == date and r.get("time", "") == time_str
    )]
    try:
        write_all(DOCTOR_UNAVAIL_FILE, DOCTOR_UNAVAIL_HEADERS, new_rows)
        return True, "Slot unblocked."
    except Exception as e:
        return False, f"Failed to unblock slot: {e}"






