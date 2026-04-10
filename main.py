"""Entry point for Birthday Reminder."""
import threading
import tkinter as tk

import database
import scheduler
from app import BirthdayApp


def _make_icon_image():
    from PIL import Image, ImageDraw

    size = 64
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    draw.rectangle([6, 34, 58, 56], fill="#FDEBD0", outline="#C0392B", width=2)
    draw.rectangle([14, 22, 50, 34], fill="#F9E4B7", outline="#C0392B", width=2)
    draw.rectangle([22, 13, 42, 22], fill="#FDEBD0", outline="#C0392B", width=2)
    for cx in [27, 32, 37]:
        draw.rectangle([cx - 2, 5, cx + 2, 13], fill="#27AE60")
        draw.ellipse([cx - 3, 1, cx + 3, 9], fill="#F39C12")

    return img


def _setup_tray(root: tk.Tk):
    try:
        import pystray
    except ImportError:
        return

    try:
        icon_image = _make_icon_image()
    except Exception:
        try:
            from PIL import Image
            icon_image = Image.new("RGB", (64, 64), "#E05252")
        except Exception:
            return

    def show_window(icon=None, item=None):
        root.after(0, lambda: (root.deiconify(), root.lift(), root.focus_force()))

    def check_now(icon=None, item=None):
        import notifier
        notifier.check_and_notify()

    def quit_app(icon=None, item=None):
        tray_icon.stop()
        root.after(0, root.destroy)

    menu = pystray.Menu(
        pystray.MenuItem("Open Birthday Reminder", show_window, default=True),
        pystray.MenuItem("Check Birthdays Now", check_now),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("Quit", quit_app),
    )

    tray_icon = pystray.Icon(
        name="birthday_reminder",
        icon=icon_image,
        title="Birthday Reminder",
        menu=menu,
    )

    root.protocol("WM_DELETE_WINDOW", lambda: root.withdraw())
    threading.Thread(target=tray_icon.run, daemon=True, name="TrayThread").start()


def main():
    database.init_db()
    scheduler.start_scheduler()

    root = tk.Tk()
    BirthdayApp(root)
    _setup_tray(root)
    root.mainloop()


if __name__ == "__main__":
    main()
