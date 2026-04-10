"""
scheduler.py – runs birthday checks in a background daemon thread.
Checks once at start-up and then every day at 09:00.
"""
import threading
import time
import datetime

import notifier

_last_check_date: datetime.date | None = None


def _run():
    global _last_check_date

    # Do an immediate check when the app starts
    _last_check_date = datetime.date.today()
    notifier.check_and_notify()

    while True:
        now = datetime.datetime.now()
        today = now.date()

        # Fire at 09:00 each day (and make sure we only fire once per day)
        if now.hour == 9 and now.minute == 0 and _last_check_date != today:
            _last_check_date = today
            notifier.check_and_notify()

        # Also catch a missed 09:00 if the app was started later in the day
        if now.hour > 9 and _last_check_date != today:
            _last_check_date = today
            notifier.check_and_notify()

        time.sleep(30)  # poll every 30 seconds


def start_scheduler():
    """Start the background scheduler thread (daemon – exits when main thread exits)."""
    t = threading.Thread(target=_run, daemon=True, name="BirthdayScheduler")
    t.start()
    return t
