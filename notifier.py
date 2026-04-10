"""Desktop notifications for today's birthdays."""
import datetime

try:
    from plyer import notification as plyer_notification
    PLYER_AVAILABLE = True
except ImportError:
    PLYER_AVAILABLE = False

import database
from app_paths import get_icon_path

APP_NAME = "Birthday Reminder"
ICON_PATH = str(get_icon_path()) if get_icon_path().exists() else None


def _suffix(age: int) -> str:
    if 11 <= age % 100 <= 13:
        return "th"
    return {1: "st", 2: "nd", 3: "rd"}.get(age % 10, "th")


def _send(title: str, message: str, timeout: int = 12):
    if PLYER_AVAILABLE:
        kwargs = {
            "title": title,
            "message": message,
            "app_name": APP_NAME,
            "timeout": timeout,
        }
        if ICON_PATH:
            kwargs["app_icon"] = ICON_PATH
        try:
            plyer_notification.notify(**kwargs)
            return
        except Exception as exc:
            print(f"[Notification] {title}: {message} (plyer error: {exc})")
            return

    print(f"[Notification] {title}: {message}")


def check_and_notify() -> int:
    birthdays = database.get_todays_birthdays()
    today_year = datetime.date.today().year

    for name, birth_year, notes in birthdays:
        if birth_year:
            age = today_year - birth_year
            body = f"Wishing {name} a wonderful {age}{_suffix(age)} birthday!"
        else:
            body = f"Today is {name}'s birthday – don't forget to wish them well!"

        if notes:
            body += f"\n📝 {notes}"

        _send(title=f"🎉 Happy Birthday, {name}!", message=body)

    return len(birthdays)
