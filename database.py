import sqlite3
import datetime

from app_paths import get_db_path

DB_PATH = get_db_path()
MONTHS_DAYS = [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS birthdays (
                id      INTEGER PRIMARY KEY AUTOINCREMENT,
                name    TEXT    NOT NULL,
                day     INTEGER NOT NULL,
                month   INTEGER NOT NULL,
                year    INTEGER,
                notes   TEXT    DEFAULT ''
            )
        """)
        conn.commit()


def add_birthday(name: str, day: int, month: int, year: int | None = None, notes: str = ""):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO birthdays (name, day, month, year, notes) VALUES (?, ?, ?, ?, ?)",
            (name.strip(), day, month, year, notes.strip()),
        )
        conn.commit()


def get_all_birthdays() -> list[tuple]:
    with get_connection() as conn:
        cursor = conn.execute(
            "SELECT id, name, day, month, year, notes FROM birthdays ORDER BY month, day, name"
        )
        return [tuple(row) for row in cursor.fetchall()]


def get_birthday_by_id(birthday_id: int) -> tuple | None:
    with get_connection() as conn:
        cursor = conn.execute(
            "SELECT id, name, day, month, year, notes FROM birthdays WHERE id=?",
            (birthday_id,),
        )
        row = cursor.fetchone()
        return tuple(row) if row else None


def update_birthday(birthday_id: int, name: str, day: int, month: int, year: int | None, notes: str):
    with get_connection() as conn:
        conn.execute(
            "UPDATE birthdays SET name=?, day=?, month=?, year=?, notes=? WHERE id=?",
            (name.strip(), day, month, year, notes.strip(), birthday_id),
        )
        conn.commit()


def delete_birthday(birthday_id: int):
    with get_connection() as conn:
        conn.execute("DELETE FROM birthdays WHERE id=?", (birthday_id,))
        conn.commit()


def get_todays_birthdays() -> list[tuple]:
    today = datetime.date.today()
    with get_connection() as conn:
        cursor = conn.execute(
            "SELECT name, year, notes FROM birthdays WHERE day=? AND month=?",
            (today.day, today.month),
        )
        return [tuple(row) for row in cursor.fetchall()]


def days_until_birthday(day: int, month: int) -> int:
    today = datetime.date.today()
    safe_day = min(day, MONTHS_DAYS[month - 1])
    try:
        bday_this_year = datetime.date(today.year, month, safe_day)
    except ValueError:
        bday_this_year = datetime.date(today.year, month, 28)

    if bday_this_year >= today:
        return (bday_this_year - today).days

    try:
        bday_next_year = datetime.date(today.year + 1, month, safe_day)
    except ValueError:
        bday_next_year = datetime.date(today.year + 1, month, 28)
    return (bday_next_year - today).days
