"""A simple desktop GUI for the Hotel Management System.

Run with: python gui.py
Uses the existing models.py and services.py; no extra packages are required.
"""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime, timedelta

from models import HotelError
from services import RoomService, ReservationService, PRICING_PLANS

BG = "#F4F6FA"
NAVY = "#17243A"
NAVY_LIGHT = "#243650"
ACCENT = "#2C9C91"
TEXT = "#243247"
MUTED = "#778397"
WHITE = "#FFFFFF"


class HotelApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Haven Hotel | Management")
        self.geometry("1180x740")
        self.minsize(980, 640)
        self.configure(bg=BG)

        self.rooms = RoomService()
        self.hotel = ReservationService(self.rooms)
        self.load_sample_data()
        self.selected_reservation = None
        self.current_page = "Dashboard"

        self.setup_style()
        self.build_layout()
        self.show_page("Dashboard")

    def load_sample_data(self):
        for number, kind in [
            ("101", "Standard"), ("102", "Standard"), ("103", "Standard"),
            ("201", "Deluxe"), ("202", "Deluxe"), ("301", "Suite")
        ]:
            self.rooms.add_room(number, kind)

    def setup_style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Treeview", background=WHITE, foreground=TEXT,
                        fieldbackground=WHITE, rowheight=36, borderwidth=0,
                        font=("Segoe UI", 10))
        style.configure("Treeview.Heading", background="#EAF0F5",
                        foreground="#526176", font=("Segoe UI", 9, "bold"),
                        relief="flat", padding=(10, 10))
        style.map("Treeview", background=[("selected", "#DCEFEB")],
                  foreground=[("selected", NAVY)])
        style.configure("TCombobox", padding=7)
        style.configure("TEntry", padding=8)

    def build_layout(self):
        sidebar = tk.Frame(self, bg=NAVY, width=220)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        brand = tk.Frame(sidebar, bg=NAVY)
        brand.pack(fill="x", padx=22, pady=(28, 34))
        tk.Label(brand, text="H", bg=ACCENT, fg=WHITE,
                 font=("Segoe UI", 18, "bold"), width=2, height=1).pack(side="left")
        brand_text = tk.Frame(brand, bg=NAVY)
        brand_text.pack(side="left", padx=10)
        tk.Label(brand_text, text="HAVEN HOTEL", bg=NAVY, fg=WHITE,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w")
        tk.Label(brand_text, text="MANAGEMENT", bg=NAVY, fg="#AAB7C8",
                 font=("Segoe UI", 8)).pack(anchor="w", pady=(2, 0))

        tk.Label(sidebar, text="WORKSPACE", bg=NAVY, fg="#8796AA",
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=24, pady=(0, 10))
        self.nav_buttons = {}
        for name, symbol in [("Dashboard", "▦"), ("Rooms", "▤"),
                             ("Guests", "♙"), ("Reservations", "▣")]:
            button = tk.Button(sidebar, text=f"  {symbol}    {name}",
                               command=lambda page=name: self.show_page(page),
                               bg=NAVY, fg="#D6DFEA", activebackground=NAVY_LIGHT,
                               activeforeground=WHITE, relief="flat", bd=0,
                               anchor="w", padx=18, pady=13,
                               font=("Segoe UI", 10), cursor="hand2")
            button.pack(fill="x", padx=12, pady=2)
            self.nav_buttons[name] = button

        tk.Frame(sidebar, bg="#35465D", height=1).pack(fill="x", padx=20, pady=22)
        tk.Label(sidebar, text="BCS 305  •  HOTEL SYSTEM", bg=NAVY,
                 fg="#8796AA", font=("Segoe UI", 8)).pack(side="bottom", pady=20)

        main = tk.Frame(self, bg=BG)
        main.pack(side="left", fill="both", expand=True)
        header = tk.Frame(main, bg=WHITE, height=76)
        header.pack(fill="x")
        header.pack_propagate(False)
        self.page_title = tk.Label(header, text="Dashboard", bg=WHITE, fg=NAVY,
                                   font=("Segoe UI", 18, "bold"))
        self.page_title.pack(side="left", padx=30)
        tk.Label(header, text="FRONT DESK", bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack(side="right", padx=30)

        self.content = tk.Frame(main, bg=BG)
        self.content.pack(fill="both", expand=True, padx=30, pady=26)

    def show_page(self, page):
        self.current_page = page
        self.page_title.config(text=page)
        for name, button in self.nav_buttons.items():
            button.config(bg=NAVY_LIGHT if name == page else NAVY,
                          fg=WHITE if name == page else "#D6DFEA")
        for child in self.content.winfo_children():
            child.destroy()
        if page == "Dashboard":
            self.dashboard()
        elif page == "Rooms":
            self.rooms_page()
        elif page == "Guests":
            self.guests_page()
        else:
            self.reservations_page()

    def heading(self, parent, title, subtitle):
        tk.Label(parent, text=title, bg=BG, fg=NAVY,
                 font=("Segoe UI", 15, "bold")).pack(anchor="w")
        tk.Label(parent, text=subtitle, bg=BG, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(4, 18))

    def button(self, parent, text, command, primary=True):
        return tk.Button(parent, text=text, command=command,
                         bg=ACCENT if primary else WHITE,
                         fg=WHITE if primary else TEXT,
                         activebackground="#25877E" if primary else "#EAF0F5",
                         activeforeground=WHITE if primary else TEXT,
                         relief="flat", bd=0, padx=16, pady=9,
                         font=("Segoe UI", 9, "bold"), cursor="hand2")

    def card(self, parent, label, value, note):
        frame = tk.Frame(parent, bg=WHITE, padx=20, pady=17,
                         highlightthickness=1, highlightbackground="#E8EDF3")
        tk.Label(frame, text=label.upper(), bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(frame, text=str(value), bg=WHITE, fg=NAVY,
                 font=("Segoe UI", 23, "bold")).pack(anchor="w", pady=(8, 2))
        tk.Label(frame, text=note, bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 8)).pack(anchor="w")
        return frame

    def dashboard(self):
        self.heading(self.content, "Welcome back", "Here's what's happening at your hotel today.")
        stats = tk.Frame(self.content, bg=BG)
        stats.pack(fill="x")
        total = len(self.rooms.list_rooms())
        active = sum(r.status in ("Booked", "Checked in") for r in self.hotel.list_reservations())
        checked = sum(r.status == "Checked in" for r in self.hotel.list_reservations())
        guests = len(self.hotel.guests)
        for i, data in enumerate([
            ("Total rooms", total, "Across all room types"),
            ("Active reservations", active, "Booked or checked in"),
            ("Currently checked in", checked, "Guests staying now"),
            ("Registered guests", guests, "Guest profiles")
        ]):
            self.card(stats, *data).grid(row=0, column=i, sticky="nsew",
                                         padx=(0 if i == 0 else 9, 0), pady=4)
            stats.grid_columnconfigure(i, weight=1)

        lower = tk.Frame(self.content, bg=BG)
        lower.pack(fill="both", expand=True, pady=(24, 0))
        left = tk.Frame(lower, bg=WHITE, padx=20, pady=18,
                        highlightthickness=1, highlightbackground="#E8EDF3")
        left.pack(side="left", fill="both", expand=True, padx=(0, 12))
        tk.Label(left, text="Recent reservations", bg=WHITE, fg=NAVY,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 14))
        self.make_table(left, ("ID", "Guest", "Room", "Check-in", "Status"),
                        [(r.id, r.guest.name, r.room.number,
                          r.check_in.strftime("%d %b %Y"), r.status)
                         for r in self.hotel.list_reservations()[-6:]])
        right = tk.Frame(lower, bg=WHITE, padx=20, pady=18,
                         highlightthickness=1, highlightbackground="#E8EDF3")
        right.pack(side="left", fill="y")
        tk.Label(right, text="Quick actions", bg=WHITE, fg=NAVY,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 14))
        for label, action in [
            ("＋  New reservation", self.new_reservation),
            ("＋  Add guest", self.new_guest),
            ("＋  Add room", self.new_room),
            ("View all reservations", lambda: self.show_page("Reservations"))
        ]:
            self.button(right, label, action, primary=("New" in label or "Add" in label)).pack(fill="x", pady=5)

    def make_table(self, parent, columns, rows):
        wrap = tk.Frame(parent, bg=WHITE)
        wrap.pack(fill="both", expand=True)
        tree = ttk.Treeview(wrap, columns=columns, show="headings", height=11)
        for col in columns:
            tree.heading(col, text=col.upper())
            tree.column(col, width=125, minwidth=80, anchor="w")
        scrollbar = ttk.Scrollbar(wrap, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        for row in rows:
            tree.insert("", "end", values=row)
        return tree

    def section_header(self, title, subtitle, action_text, action):
        top = tk.Frame(self.content, bg=BG)
        top.pack(fill="x", pady=(0, 18))
        left = tk.Frame(top, bg=BG)
        left.pack(side="left")
        self.heading(left, title, subtitle)
        self.button(top, action_text, action).pack(side="right", pady=4)

    def rooms_page(self):
        self.section_header("Room directory", "Manage room types, rates and availability.",
                            "+ Add room", self.new_room)
        rows = [(r.number, r.room_type, f"{r.beds} bed(s)", f"AED {r.rate:,.0f}",
                 "Available" if r.is_free(date.today(), date.today() + timedelta(days=1)) else "Occupied")
                for r in self.rooms.list_rooms()]
        panel = tk.Frame(self.content, bg=WHITE, padx=18, pady=18)
        panel.pack(fill="both", expand=True)
        self.make_table(panel, ("Room", "Room type", "Beds", "Rate / night", "Availability"), rows)

    def guests_page(self):
        self.section_header("Guest directory", "All registered hotel guests.",
                            "+ Add guest", self.new_guest)
        panel = tk.Frame(self.content, bg=WHITE, padx=18, pady=18)
        panel.pack(fill="both", expand=True)
        rows = [(g.id, g.name, g.email or "—") for g in self.hotel.guests.values()]
        self.make_table(panel, ("Guest ID", "Guest name", "Email"), rows)

    def reservations_page(self):
        self.section_header("Reservations", "Track bookings and manage guest stays.",
                            "+ New reservation", self.new_reservation)
        actions = tk.Frame(self.content, bg=BG)
        actions.pack(fill="x", pady=(0, 12))
        table_panel = tk.Frame(self.content, bg=WHITE, padx=18, pady=18)
        table_panel.pack(fill="both", expand=True)
        rows = [(r.id, r.guest.name, r.room.number,
                 r.check_in.strftime("%d %b %Y"), r.check_out.strftime("%d %b %Y"),
                 r.status, f"AED {r.total_price():,.0f}")
                for r in self.hotel.list_reservations()]
        tree = self.make_table(table_panel,
                               ("ID", "Guest", "Room", "Check-in", "Check-out", "Status", "Total"), rows)
        self.button(actions, "Check in", lambda: self.reservation_action(tree, "check_in"), False).pack(side="left", padx=(0, 7))
        self.button(actions, "Check out", lambda: self.reservation_action(tree, "check_out"), False).pack(side="left", padx=7)
        self.button(actions, "Cancel", lambda: self.reservation_action(tree, "cancel"), False).pack(side="left", padx=7)

    def reservation_action(self, tree, action):
        selected = tree.selection()
        if not selected:
            messagebox.showinfo("Select reservation", "Please select a reservation first.")
            return
        reservation_id = tree.item(selected[0], "values")[0]
        try:
            getattr(self.hotel, action)(reservation_id)
            messagebox.showinfo("Success", f"Reservation {reservation_id} updated.")
            self.show_page("Reservations")
        except HotelError as error:
            messagebox.showerror("Unable to update reservation", str(error))

    def dialog(self, title, fields, on_save):
        win = tk.Toplevel(self)
        win.title(title)
        win.configure(bg=WHITE)
        win.resizable(False, False)
        win.transient(self)
        win.grab_set()
        tk.Label(win, text=title, bg=WHITE, fg=NAVY,
                 font=("Segoe UI", 15, "bold")).pack(anchor="w", padx=24, pady=(22, 4))
        tk.Label(win, text="Enter the details below.", bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", padx=24, pady=(0, 14))
        form = tk.Frame(win, bg=WHITE)
        form.pack(fill="both", padx=24)
        widgets = {}
        for label, kind, options, default in fields:
            tk.Label(form, text=label, bg=WHITE, fg=TEXT,
                     font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(8, 4))
            if kind == "choice":
                widget = ttk.Combobox(form, values=options, state="readonly", width=34)
                if default:
                    widget.set(default)
            else:
                widget = ttk.Entry(form, width=37)
                if default:
                    widget.insert(0, default)
            widget.pack(fill="x")
            widgets[label] = widget

        def save():
            values = {label: widget.get().strip() for label, widget in widgets.items()}
            try:
                on_save(values)
                win.destroy()
                self.show_page(self.current_page)
            except (HotelError, ValueError) as error:
                messagebox.showerror("Please check the details", str(error), parent=win)

        footer = tk.Frame(win, bg=WHITE)
        footer.pack(fill="x", padx=24, pady=22)
        self.button(footer, "Save", save).pack(side="right")
        self.button(footer, "Cancel", win.destroy, False).pack(side="right", padx=8)
        win.update_idletasks()
        win.geometry(f"+{self.winfo_rootx()+220}+{self.winfo_rooty()+100}")

    def new_guest(self):
        self.dialog("Add guest", [
            ("Guest name", "entry", None, ""),
            ("Email address", "entry", None, "")
        ], lambda v: self.hotel.add_guest(v["Guest name"], v["Email address"]))

    def new_room(self):
        self.dialog("Add room", [
            ("Room number", "entry", None, ""),
            ("Room type", "choice", ["Standard", "Deluxe", "Suite"], "Standard"),
            ("Rate per night (optional)", "entry", None, "")
        ], lambda v: self.rooms.add_room(
            v["Room number"], v["Room type"],
            float(v["Rate per night (optional)"]) if v["Rate per night (optional)"] else None
        ))

    def new_reservation(self):
        if not self.hotel.guests:
            messagebox.showinfo("Add a guest first", "Please register a guest before making a reservation.")
            self.new_guest()
            return
        if not self.rooms.list_rooms():
            messagebox.showinfo("No rooms", "Please add a room before making a reservation.")
            return
        guest_options = [f"{g.id} - {g.name}" for g in self.hotel.guests.values()]
        room_options = [r.number for r in self.rooms.list_rooms()]
        self.dialog("New reservation", [
            ("Guest", "choice", guest_options, guest_options[0]),
            ("Room number", "choice", room_options, room_options[0]),
            ("Check-in (YYYY-MM-DD)", "entry", None, date.today().isoformat()),
            ("Number of nights", "entry", None, "1")
        ], self.save_reservation)

    def save_reservation(self, values):
        guest_id = values["Guest"].split(" - ", 1)[0]
        start = datetime.strptime(values["Check-in (YYYY-MM-DD)"], "%Y-%m-%d").date()
        nights = int(values["Number of nights"])
        if nights < 1:
            raise ValueError("Number of nights must be at least 1.")
        reservation = self.hotel.reserve(guest_id, values["Room number"],
                                         start, start + timedelta(days=nights))
        messagebox.showinfo("Reservation created",
                            f"{reservation.id} has been booked.\nTotal: AED {reservation.total_price():,.2f}")

if __name__ == "__main__":
    HotelApp().mainloop()
