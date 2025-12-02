import csv
import os
import tempfile
import time
from pathlib import Path
from typing import Dict, Iterable, List, Optional
import threading

try:
    import fcntl  # type: ignore
except Exception:  # pragma: no cover
    fcntl = None  # Windows fallback: no-op locks


DEFAULT_DATA_DIR = Path(__file__).resolve().parent.parent / "data"
# Module-level paths that can be refreshed from env (for tests)
DATA_DIR = Path(os.environ.get("SMARTMED_DATA_DIR", str(DEFAULT_DATA_DIR)))
USERS_FILE = DATA_DIR / "users.csv"
DOCTORS_FILE = DATA_DIR / "doctors.csv"
APPOINTMENTS_FILE = DATA_DIR / "appointments.csv"
DOCTOR_UNAVAIL_FILE = DATA_DIR / "doctor_unavailability.csv"

USERS_HEADERS = [
    "user_id",
    "role",
    "name",
    "email",
    "password_hash",
    "specialty",
    "location",
    "availability",
]

DOCTORS_HEADERS = [
    "doctor_id",
    "name",
    "specialty",
    "location",
    "availability",
]

APPOINTMENTS_HEADERS = [
    "appointment_id",
    "patient_id",
    "doctor_id",
    "date",
    "time",
    "status",
    "created_at",
    "notes",
]

DOCTOR_UNAVAIL_HEADERS = [
    "doctor_id",
    "date",
    "time",
]


def _ensure_directory(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def ensure_csv(file_path: Path, headers: List[str]) -> None:
    _ensure_directory(file_path.parent)
    if not file_path.exists():
        with open(file_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()


def _lock_file(f, exclusive: bool) -> None:
    if fcntl is None:
        return
    fcntl.flock(f.fileno(), fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH)


def _unlock_file(f) -> None:
    if fcntl is None:
        return
    fcntl.flock(f.fileno(), fcntl.LOCK_UN)


def read_csv(file_path: Path, headers: List[str]) -> List[Dict[str, str]]:
    ensure_csv(file_path, headers)
    with open(file_path, "r", newline="", encoding="utf-8") as f:
        _lock_file(f, exclusive=False)
        try:
            reader = csv.DictReader(f)
            return [dict(row) for row in reader]
        finally:
            _unlock_file(f)


def write_all(file_path: Path, headers: List[str], rows: Iterable[Dict[str, str]]) -> None:
    ensure_csv(file_path, headers)
    tmp_fd, tmp_name = tempfile.mkstemp(prefix=file_path.name, dir=str(file_path.parent))
    try:
        with os.fdopen(tmp_fd, "w", newline="", encoding="utf-8") as tmp_f:
            _lock_file(tmp_f, exclusive=True)
            writer = csv.DictWriter(tmp_f, fieldnames=headers)
            writer.writeheader()
            for row in rows:
                writer.writerow({k: row.get(k, "") for k in headers})
            tmp_f.flush()
            os.fsync(tmp_f.fileno())
            _unlock_file(tmp_f)
        # On Windows, ensure the destination file is not locked
        # Give the OS a moment to release the file handle
        time.sleep(0.01)
        # Remove destination if it exists (Windows requires this)
        if os.path.exists(file_path):
            os.remove(file_path)
        os.rename(tmp_name, file_path)
    finally:
        try:
            if os.path.exists(tmp_name):
                os.remove(tmp_name)
        except Exception:
            pass


def append_row(file_path: Path, headers: List[str], row: Dict[str, str]) -> None:
    ensure_csv(file_path, headers)
    # Retry loop in case of transient replace contention
    for _ in range(3):
        rows = read_csv(file_path, headers)
        rows.append({k: row.get(k, "") for k in headers})
        try:
            write_all(file_path, headers, rows)
            return
        except Exception:
            time.sleep(0.05)
    # Final attempt; let exceptions surface
    rows = read_csv(file_path, headers)
    rows.append({k: row.get(k, "") for k in headers})
    write_all(file_path, headers, rows)


def upsert_row(
    file_path: Path,
    headers: List[str],
    match_key: str,
    match_value: str,
    new_row: Dict[str, str],
) -> None:
    ensure_csv(file_path, headers)
    rows = read_csv(file_path, headers)
    updated = False
    for idx, r in enumerate(rows):
        if r.get(match_key, "") == match_value:
            rows[idx] = {k: new_row.get(k, r.get(k, "")) for k in headers}
            updated = True
            break
    if not updated:
        rows.append({k: new_row.get(k, "") for k in headers})
    write_all(file_path, headers, rows)


def replace_where(
    file_path: Path,
    headers: List[str],
    predicate,
    transform,
) -> None:
    rows = read_csv(file_path, headers)
    new_rows = [transform(r) if predicate(r) else r for r in rows]
    write_all(file_path, headers, new_rows)


def init_all_csvs() -> None:
    reset_paths_from_env()
    ensure_csv(USERS_FILE, USERS_HEADERS)
    ensure_csv(DOCTORS_FILE, DOCTORS_HEADERS)
    ensure_csv(APPOINTMENTS_FILE, APPOINTMENTS_HEADERS)
    ensure_csv(DOCTOR_UNAVAIL_FILE, DOCTOR_UNAVAIL_HEADERS)


def reset_paths_from_env() -> None:
    global DATA_DIR, USERS_FILE, DOCTORS_FILE, APPOINTMENTS_FILE, DOCTOR_UNAVAIL_FILE
    DATA_DIR = Path(os.environ.get("SMARTMED_DATA_DIR", str(DEFAULT_DATA_DIR)))
    USERS_FILE = DATA_DIR / "users.csv"
    DOCTORS_FILE = DATA_DIR / "doctors.csv"
    APPOINTMENTS_FILE = DATA_DIR / "appointments.csv"
    DOCTOR_UNAVAIL_FILE = DATA_DIR / "doctor_unavailability.csv"


def transactional_update(file_path: Path, headers: List[str], updater):
    """
    Execute an atomic read-check-write under an exclusive lock on the original file.
    The updater receives a list of rows and must return (ok: bool, new_rows: List[Dict]] | None, error: str | None).
    """
    ensure_csv(file_path, headers)
    lock = _get_process_lock_for(file_path)
    with lock:
        with open(file_path, "r+", newline="", encoding="utf-8") as f:
            _lock_file(f, exclusive=True)
            try:
                reader = csv.DictReader(f)
                current_rows = [dict(r) for r in reader]
                ok, new_rows, err = updater(current_rows)
                if not ok:
                    return False, err
            finally:
                _unlock_file(f)
        # File is now closed, safe to remove and replace on Windows
        write_all(file_path, headers, new_rows)
        return True, None


_PROCESS_LOCKS: Dict[str, threading.Lock] = {}


def _get_process_lock_for(file_path: Path) -> threading.Lock:
    key = str(file_path.resolve())
    lock = _PROCESS_LOCKS.get(key)
    if lock is None:
        lock = threading.Lock()
        _PROCESS_LOCKS[key] = lock
    return lock


