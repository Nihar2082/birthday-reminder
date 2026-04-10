"""
app.py – Main Tkinter window for Birthday Reminder.
"""
import tkinter as tk
from tkinter import ttk, messagebox
import datetime

import database
import notifier

MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]

ORDINAL_SUFFIX = {1: "st", 2: "nd", 3: "rd"}


def ordinal(n: int) -> str:
    if 11 <= n % 100 <= 13:
        return f"{n}th"
    return f"{n}{ORDINAL_SUFFIX.get(n % 10, 'th')}"


# ──────────────────────────────────────────────────────────────────────────────
# Add / Edit dialog
# ──────────────────────────────────────────────────────────────────────────────

class AddEditDialog(tk.Toplevel):
    def __init__(self, parent: tk.Misc, title: str = "Add Birthday", birthday: tuple | None = None):
        super().__init__(parent)
        self.title(title)
        self.resizable(False, False)
        self.grab_set()
        self.result: tuple | None = None

        self._build_ui()

        if birthday:
            self._populate(birthday)
        else:
            # Sensible defaults
            self.day_var.set("1")
            self.month_var.set(MONTHS[0])

        self._center_on(parent)
        self.name_entry.focus_set()

    # ── UI ──────────────────────────────────────────────────────────────────

    def _build_ui(self):
        pad = {"padx": 8, "pady": 5}

        outer = ttk.Frame(self, padding=16)
        outer.pack(fill=tk.BOTH, expand=True)

        # Name
        ttk.Label(outer, text="Name *").grid(row=0, column=0, sticky=tk.W, **pad)
        self.name_var = tk.StringVar()
        self.name_entry = ttk.Entry(outer, textvariable=self.name_var, width=32)
        self.name_entry.grid(row=0, column=1, columnspan=2, sticky=tk.EW, **pad)

        # Day
        ttk.Label(outer, text="Day *").grid(row=1, column=0, sticky=tk.W, **pad)
        self.day_var = tk.StringVar()
        ttk.Spinbox(outer, from_=1, to=31, textvariable=self.day_var, width=6).grid(
            row=1, column=1, sticky=tk.W, **pad
        )

        # Month
        ttk.Label(outer, text="Month *").grid(row=2, column=0, sticky=tk.W, **pad)
        self.month_var = tk.StringVar()
        ttk.Combobox(
            outer, textvariable=self.month_var, values=MONTHS, width=14, state="readonly"
        ).grid(row=2, column=1, columnspan=2, sticky=tk.W, **pad)

        # Year (optional)
        ttk.Label(outer, text="Year").grid(row=3, column=0, sticky=tk.W, **pad)
        self.year_var = tk.StringVar()
        ttk.Entry(outer, textvariable=self.year_var, width=10).grid(
            row=3, column=1, sticky=tk.W, **pad
        )
        ttk.Label(outer, text="(optional)", foreground="#888").grid(row=3, column=2, sticky=tk.W)

        # Notes
        ttk.Label(outer, text="Notes").grid(row=4, column=0, sticky=tk.NW, **pad)
        self.notes_text = tk.Text(outer, width=32, height=3, relief=tk.SOLID, bd=1)
        self.notes_text.grid(row=4, column=1, columnspan=2, sticky=tk.EW, **pad)

        # Separator + buttons
        ttk.Separator(outer, orient="horizontal").grid(
            row=5, column=0, columnspan=3, sticky=tk.EW, pady=(12, 4)
        )
        btn_frame = ttk.Frame(outer)
        btn_frame.grid(row=6, column=0, columnspan=3, pady=(0, 4))
        ttk.Button(btn_frame, text="💾  Save", command=self._save, width=12).pack(side=tk.LEFT, padx=6)
        ttk.Button(btn_frame, text="Cancel", command=self.destroy, width=10).pack(side=tk.LEFT, padx=6)

    def _populate(self, birthday: tuple):
        _id, name, day, month, year, notes = birthday
        self.name_var.set(name)
        self.day_var.set(str(day))
        self.month_var.set(MONTHS[month - 1])
        if year:
            self.year_var.set(str(year))
        if notes:
            self.notes_text.insert("1.0", notes)

    def _center_on(self, parent: tk.Misc):
        self.update_idletasks()
        pw, ph = parent.winfo_width(), parent.winfo_height()
        px, py = parent.winfo_rootx(), parent.winfo_rooty()
        w, h = self.winfo_width(), self.winfo_height()
        self.geometry(f"+{px + (pw - w) // 2}+{py + (ph - h) // 2}")

    # ── Validation & save ───────────────────────────────────────────────────

    def _save(self):
        name = self.name_var.get().strip()
        day_str = self.day_var.get().strip()
        month_str = self.month_var.get().strip()
        year_str = self.year_var.get().strip()
        notes = self.notes_text.get("1.0", tk.END).strip()

        if not name:
            messagebox.showerror("Validation", "Name is required.", parent=self)
            return

        try:
            day = int(day_str)
            assert 1 <= day <= 31
        except (ValueError, AssertionError):
            messagebox.showerror("Validation", "Day must be between 1 and 31.", parent=self)
            return

        if month_str not in MONTHS:
            messagebox.showerror("Validation", "Please select a valid month.", parent=self)
            return
        month = MONTHS.index(month_str) + 1

        # Validate day-in-month roughly
        max_days = [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][month - 1]
        if day > max_days:
            messagebox.showerror(
                "Validation", f"{month_str} has at most {max_days} days.", parent=self
            )
            return

        year: int | None = None
        if year_str:
            try:
                year = int(year_str)
                current_year = datetime.date.today().year
                assert 1900 <= year <= current_year
            except (ValueError, AssertionError):
                messagebox.showerror(
                    "Validation",
                    f"Year must be between 1900 and {datetime.date.today().year}.",
                    parent=self,
                )
                return

        self.result = (name, day, month, year, notes)
        self.destroy()


# ──────────────────────────────────────────────────────────────────────────────
# Main application window
# ──────────────────────────────────────────────────────────────────────────────

class BirthdayApp:
    ACCENT = "#E05252"          # header / accent colour
    TODAY_BG = "#FFF3CD"        # row highlight for today's birthday
    SOON_BG = "#E8F5E9"         # row highlight for upcoming (≤ 7 days)

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Birthday Reminder 🎂")
        self.root.geometry("760x520")
        self.root.minsize(600, 420)
        self._apply_style()
        self._build_ui()
        self.refresh()

    # ── Styling ─────────────────────────────────────────────────────────────

    def _apply_style(self):
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("Accent.TButton", foreground="white", background=self.ACCENT, padding=4)
        style.map("Accent.TButton", background=[("active", "#c94444")])
        style.configure("Treeview", rowheight=26, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

    # ── UI ──────────────────────────────────────────────────────────────────

    def _build_ui(self):
        # ── Header bar ──────────────────────────────────────────────────────
        header = tk.Frame(self.root, bg=self.ACCENT, pady=14)
        header.pack(fill=tk.X)
        tk.Label(
            header,
            text="🎂  Birthday Reminder",
            font=("Segoe UI", 17, "bold"),
            bg=self.ACCENT,
            fg="white",
        ).pack()

        # ── Toolbar ─────────────────────────────────────────────────────────
        toolbar = ttk.Frame(self.root, padding=(10, 6, 10, 2))
        toolbar.pack(fill=tk.X)

        ttk.Button(toolbar, text="➕  Add", command=self.add_birthday, width=10).pack(side=tk.LEFT, padx=3)
        ttk.Button(toolbar, text="✏️  Edit", command=self.edit_birthday, width=10).pack(side=tk.LEFT, padx=3)
        ttk.Button(toolbar, text="🗑  Delete", command=self.delete_birthday, width=10).pack(side=tk.LEFT, padx=3)
        ttk.Separator(toolbar, orient="vertical").pack(side=tk.LEFT, fill=tk.Y, padx=8, pady=2)
        ttk.Button(toolbar, text="🔔  Check Now", command=self.check_now, width=14).pack(side=tk.LEFT, padx=3)

        # Search (right-aligned)
        ttk.Label(toolbar, text="Search:").pack(side=tk.RIGHT, padx=(0, 4))
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.refresh())
        ttk.Entry(toolbar, textvariable=self.search_var, width=22).pack(side=tk.RIGHT)

        # ── Table ───────────────────────────────────────────────────────────
        table_frame = ttk.Frame(self.root, padding=(10, 4, 10, 4))
        table_frame.pack(fill=tk.BOTH, expand=True)

        cols = ("name", "birthday", "age", "days_until", "notes")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings", selectmode="browse")

        self.tree.heading("name",      text="Name",        anchor=tk.W)
        self.tree.heading("birthday",  text="Birthday",    anchor=tk.W)
        self.tree.heading("age",       text="Age",         anchor=tk.CENTER)
        self.tree.heading("days_until",text="Days Until",  anchor=tk.CENTER)
        self.tree.heading("notes",     text="Notes",       anchor=tk.W)

        self.tree.column("name",       width=160, minwidth=100, anchor=tk.W)
        self.tree.column("birthday",   width=130, minwidth=90,  anchor=tk.W)
        self.tree.column("age",        width=55,  minwidth=45,  anchor=tk.CENTER)
        self.tree.column("days_until", width=115, minwidth=90,  anchor=tk.CENTER)
        self.tree.column("notes",      width=260, minwidth=120, anchor=tk.W)

        sb = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree.tag_configure("today",    background=self.TODAY_BG)
        self.tree.tag_configure("soon",     background=self.SOON_BG)

        self.tree.bind("<Double-1>", lambda _e: self.edit_birthday())
        self.tree.bind("<Delete>",   lambda _e: self.delete_birthday())

        # ── Status bar ──────────────────────────────────────────────────────
        self.status_var = tk.StringVar(value="Loading…")
        ttk.Label(
            self.root,
            textvariable=self.status_var,
            relief=tk.SUNKEN,
            anchor=tk.W,
            padding=(8, 2),
        ).pack(fill=tk.X, side=tk.BOTTOM)

    # ── Data loading ────────────────────────────────────────────────────────

    def refresh(self):
        q = self.search_var.get().strip().lower()
        for iid in self.tree.get_children():
            self.tree.delete(iid)

        rows = database.get_all_birthdays()
        today = datetime.date.today()
        count = 0

        for _id, name, day, month, year, notes in rows:
            if q and q not in name.lower() and q not in (notes or "").lower():
                continue

            # ── Formatted birthday string ────────────────────────────────
            birthday_str = f"{MONTHS[month - 1][:3]} {day}"
            if year:
                birthday_str += f", {year}"

            # ── Age ──────────────────────────────────────────────────────
            age_str = ""
            if year:
                age = today.year - year
                if (month, day) > (today.month, today.day):
                    age -= 1
                age_str = str(age)

            # ── Days until ───────────────────────────────────────────────
            days = database.days_until_birthday(day, month)
            if days == 0:
                days_str = "🎉 TODAY!"
                tag = "today"
            elif days <= 7:
                days_str = f"{days} day{'s' if days > 1 else ''}"
                tag = "soon"
            else:
                days_str = f"{days} days"
                tag = ""

            self.tree.insert(
                "", tk.END,
                iid=str(_id),
                values=(name, birthday_str, age_str, days_str, notes or ""),
                tags=(tag,),
            )
            count += 1

        today_str = today.strftime("%B %d, %Y")
        self.status_var.set(f"  {count} birthday(s) stored   |   Today is {today_str}")

    # ── Actions ─────────────────────────────────────────────────────────────

    def add_birthday(self):
        dlg = AddEditDialog(self.root, "Add Birthday")
        self.root.wait_window(dlg)
        if dlg.result:
            name, day, month, year, notes = dlg.result
            database.add_birthday(name, day, month, year, notes)
            self.refresh()

    def edit_birthday(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Edit", "Please select a birthday to edit.", parent=self.root)
            return
        bid = int(sel[0])
        birthday = database.get_birthday_by_id(bid)
        if not birthday:
            return
        dlg = AddEditDialog(self.root, "Edit Birthday", birthday)
        self.root.wait_window(dlg)
        if dlg.result:
            name, day, month, year, notes = dlg.result
            database.update_birthday(bid, name, day, month, year, notes)
            self.refresh()

    def delete_birthday(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Delete", "Please select a birthday to delete.", parent=self.root)
            return
        name = self.tree.item(sel[0])["values"][0]
        if messagebox.askyesno("Delete", f"Delete the birthday entry for {name}?", parent=self.root):
            database.delete_birthday(int(sel[0]))
            self.refresh()

    def check_now(self):
        count = notifier.check_and_notify()
        if count == 0:
            messagebox.showinfo("No birthdays today", "No birthdays today – come back tomorrow! 🎈", parent=self.root)
        else:
            messagebox.showinfo(
                "Birthdays today!",
                f"Found {count} birthday(s) today. Notifications sent! 🎉",
                parent=self.root,
            )
