# Birthday Reminder

A small desktop app for storing birthdays locally and showing desktop notifications.

## What was prepared for packaging

This version is cleaned and made packaging-ready:

- removed virtual environment and cache files
- removed the sample `birthdays.db`
- added a proper app icon
- added Windows PyInstaller build files
- changed database storage so the packaged app writes to a user-writable folder
  instead of trying to save beside the `.exe`

### Database location

When you run from source, the database is created in the project folder.

When you run the packaged app:

- **Windows:** `%APPDATA%\Birthday Reminder\birthdays.db`
- **macOS:** `~/Library/Application Support/Birthday Reminder/birthdays.db`
- **Linux:** `~/.local/share/Birthday Reminder/birthdays.db`

That avoids permission issues after packaging.

## Run from source

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
python main.py
```

## Build a Windows `.exe`

### Option 1: folder build
This is usually the safest option.

1. Open the project folder on Windows.
2. Double-click `build_windows.bat`
3. Your app will be created in:

```text
dist\BirthdayReminder\
```

Run `BirthdayReminder.exe` from that folder.

### Option 2: single-file `.exe`

1. Open the project folder on Windows.
2. Double-click `build_windows_onefile.bat`
3. Your app will be created in:

```text
dist\BirthdayReminder.exe
```

## Important note about building

A real Windows `.exe` should be built on **Windows**.
PyInstaller is platform-specific, so building on Linux usually creates a Linux binary, not a Windows one.

## Main files

```text
app.py
app_paths.py
database.py
main.py
notifier.py
scheduler.py
BirthdayReminder.spec
build_windows.bat
build_windows_onefile.bat
assets/birthday.ico
```
