"""Hotel Management System desktop application.

Run with: python gui.py
The interface has separate Guest, Front Desk and Manager workspaces.
Business rules remain in services.py; this file only handles the user interface.
"""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime, timedelta

from models import HotelError
from services import RoomService, ReservationService, PRICING_PLANS


# Boutique-hotel palette: warm ivory, plum and muted brass.
BG = "#F5F0E8"
PANEL = "#FFFDFA"
INK = "#332B35"
DARK = "#28222C"
PLUM = "#594456"
BRASS = "#B68A52"
SAGE = "#657C6B"
TEXT = "#403943"
MUTED = "#898078"
LINE = "#E8DED1"
RED = "#A64E4E"
GREEN = "#477557"


class HotelApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Morrow House | Hotel Management")
        self.geometry("1240x820")
        self.minsize(1040, 700)
        self.configure(bg=BG)

        self.rooms = RoomService()
        self.hotel = ReservationService(self.rooms)
        self.current_guest = None
        self.portal_start = date.today()
        self.portal_end = date.today() + timedelta(days=1)
        self.portal_rooms = {}
        self.current_page = "Overview"

        self.load_sample_rooms()
        self.hotel.add_listener(self.reservation_event)
        self.setup_style()
        self.build_shell()
        self.show_page("Overview")

    # ---------- initial data and visual style ----------

    def load_sample_rooms(self):
        sample = [
            ("101", "Standard"), ("102", "Standard"), ("103", "Standard"),
            ("201", "Deluxe"), ("202", "Deluxe"), ("301", "Suite"),
        ]
        for number, room_type in sample:
            self.rooms.add_room(number, room_type)

    def setup_style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "Treeview", background=PANEL, fieldbackground=PANEL, foreground=TEXT,
            rowheight=34, borderwidth=0, font=("Segoe UI", 9)
        )
        style.configure(
            "Treeview.Heading", background="#F0E8DD", foreground=PLUM,
            font=("Segoe UI", 8, "bold"), relief="flat", padding=(9, 10)
        )
        style.map("Treeview", background=[("selected", "#E8DCCB")],
                  foreground=[("selected", INK)])
        style.configure("TCombobox", padding=6)
        style.configure("TEntry", padding=7)
        style.configure("Vertical.TScrollbar", background="#E6DCCD",
                        troughcolor=PANEL, bordercolor=PANEL, arrowcolor=PLUM)

    def build_shell(self):
        # The hotel GUI uses a horizontal navigation bar rather than a sidebar.
        masthead = tk.Frame(self, bg=DARK, height=94)
        masthead.pack(fill="x")
        masthead.pack_propagate(False)

        brand = tk.Frame(masthead, bg=DARK)
        brand.pack(side="left", padx=30, pady=17)
        tk.Label(brand, text="M", bg=BRASS, fg=DARK, width=2, height=1,
                 font=("Georgia", 20, "bold")).pack(side="left", padx=(0, 13))
        words = tk.Frame(brand, bg=DARK)
        words.pack(side="left")
        tk.Label(words, text="MORROW HOUSE", bg=DARK, fg="#FFF9EF",
                 font=("Georgia", 17, "bold")).pack(anchor="w")
        tk.Label(words, text="HOTEL  •  GUEST SERVICES & OPERATIONS",
                 bg=DARK, fg="#CFC1B7", font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(3, 0))

        tk.Label(masthead, text="A considered stay, from booking to checkout.",
                 bg=DARK, fg="#D2C5BC", font=("Georgia", 10, "italic")).pack(
                     side="right", padx=32)

        nav = tk.Frame(self, bg=PANEL, highlightbackground=LINE, highlightthickness=1)
        nav.pack(fill="x")
        self.nav_buttons = {}
        items = [
            ("Overview", "Overview"),
            ("Rooms", "Rooms"),
            ("Guests", "Guest directory"),
            ("Reservations", "Reservations"),
            ("Guest Portal", "Guest self-service"),
            ("Manager", "Manager workspace"),
        ]
        for key, label in items:
            button = tk.Button(
                nav, text=key, command=lambda page=key: self.show_page(page),
                bg=PANEL, fg=MUTED, activebackground="#F0E8DD",
                activeforeground=INK, relief="flat", bd=0,
                padx=17, pady=15, font=("Segoe UI", 9, "bold"), cursor="hand2"
            )
            button.pack(side="left")
            self.nav_buttons[key] = button

        self.role_label = tk.Label(nav, text="FRONT DESK",
                                   bg=PANEL, fg=BRASS,
                                   font=("Segoe UI", 8, "bold"))
        self.role_label.pack(side="right", padx=24)

        page_header = tk.Frame(self, bg=BG)
        page_header.pack(fill="x", padx=34, pady=(23, 4))
        self.page_title = tk.Label(page_header, text="", bg=BG, fg=INK,
                                   font=("Georgia", 21, "bold"))
        self.page_title.pack(side="left")
        self.page_subtitle = tk.Label(page_header, text="", bg=BG, fg=MUTED,
                                      font=("Segoe UI", 9))
        self.page_subtitle.pack(side="left", padx=(16, 0), pady=(8, 0))

        self.notice = tk.Label(self, text="", bg=BG, fg=GREEN,
                               font=("Segoe UI", 9, "bold"), anchor="w")
        self.notice.pack(fill="x", padx=34, pady=(6, 0))

        self.content = tk.Frame(self, bg=BG)
        self.content.pack(fill="both", expand=True, padx=34, pady=(14, 28))

    def show_page(self, page):
        self.current_page = page
        self.page_title.config(text=page)
        subtitles = {
            "Overview": "A snapshot of rooms, arrivals and current stays.",
            "Rooms": "Room types, nightly rates and availability.",
            "Guests": "Guest details maintained by the front desk.",
            "Reservations": "Create, review and manage guest stays.",
            "Guest Portal": "Guests can find a room and manage their own stay.",
            "Manager": "Hotel-wide pricing and operating overview.",
        }
        self.page_subtitle.config(text=subtitles.get(page, ""))
        self.role_label.config(
            text="GUEST" if page == "Guest Portal" else
                 "MANAGER" if page == "Manager" else "FRONT DESK"
        )
        for name, button in self.nav_buttons.items():
            active = name == page
            button.config(
                bg="#EFE5D8" if active else PANEL,
                fg=PLUM if active else MUTED
            )
        for child in self.content.winfo_children():
            child.destroy()

        pages = {
            "Overview": self.overview_page,
            "Rooms": self.rooms_page,
            "Guests": self.guests_page,
            "Reservations": self.reservations_page,
            "Guest Portal": self.guest_portal_page,
            "Manager": self.manager_page,
        }
        pages[page]()
        if page == "Guest Portal":
            self.refresh_guest_bookings()

    # ---------- reusable presentation helpers ----------

    def heading(self, parent, title, subtitle):
        tk.Label(parent, text=title, bg=BG, fg=INK,
                 font=("Georgia", 14, "bold")).pack(anchor="w")
        tk.Label(parent, text=subtitle, bg=BG, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(4, 14))

    def action_button(self, parent, text, command, primary=True):
        return tk.Button(
            parent, text=text, command=command,
            bg=BRASS if primary else PANEL,
            fg=DARK if primary else TEXT,
            activebackground="#A77943" if primary else "#F0E8DD",
            activeforeground=DARK if primary else TEXT,
            relief="flat", bd=0, padx=15, pady=9,
            font=("Segoe UI", 9, "bold"), cursor="hand2"
        )

    def card(self, parent, label, value, note=""):
        frame = tk.Frame(parent, bg=PANEL, padx=18, pady=16,
                         highlightbackground=LINE, highlightthickness=1)
        tk.Label(frame, text=label.upper(), bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(frame, text=str(value), bg=PANEL, fg=PLUM,
                 font=("Georgia", 22, "bold")).pack(anchor="w", pady=(7, 1))
        if note:
            tk.Label(frame, text=note, bg=PANEL, fg=MUTED,
                     font=("Segoe UI", 8)).pack(anchor="w")
        return frame

    def make_table(self, parent, columns, rows, height=10):
        wrap = tk.Frame(parent, bg=PANEL)
        wrap.pack(fill="both", expand=True)
        tree = ttk.Treeview(wrap, columns=columns, show="headings",
                            selectmode="browse", height=height)
        for column in columns:
            tree.heading(column, text=column.upper())
            tree.column(column, width=125, minwidth=72, anchor="w", stretch=True)
        scroll = ttk.Scrollbar(wrap, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        for row in rows:
            tree.insert("", "end", values=row)
        return tree

    def section_header(self, parent, title, subtitle, action_text=None, action=None):
        top = tk.Frame(parent, bg=BG)
        top.pack(fill="x", pady=(0, 15))
        left = tk.Frame(top, bg=BG)
        left.pack(side="left")
        self.heading(left, title, subtitle)
        if action_text and action:
            self.action_button(top, action_text, action).pack(side="right", pady=5)

    def form_dialog(self, title, fields, on_save):
        """fields: (label, type, choices, default, hide_input)."""
        win = tk.Toplevel(self)
        win.title(title)
        win.configure(bg=PANEL)
        win.resizable(False, False)
        win.transient(self)
        win.grab_set()

        tk.Frame(win, bg=BRASS, height=5).pack(fill="x")
        tk.Label(win, text=title, bg=PANEL, fg=INK,
                 font=("Georgia", 15, "bold")).pack(anchor="w", padx=24, pady=(19, 4))
        tk.Label(win, text="Please complete the details below.",
                 bg=PANEL, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", padx=24, pady=(0, 10))

        body = tk.Frame(win, bg=PANEL)
        body.pack(fill="both", padx=24)
        widgets = {}
        for label, kind, choices, default, hidden in fields:
            tk.Label(body, text=label, bg=PANEL, fg=TEXT,
                     font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(9, 4))
            if kind == "choice":
                widget = ttk.Combobox(body, values=choices or [], state="readonly", width=35)
                if default:
                    widget.set(default)
            else:
                widget = ttk.Entry(body, width=38, show="*" if hidden else "")
                if default:
                    widget.insert(0, default)
            widget.pack(fill="x", ipady=2)
            widgets[label] = widget

        error_label = tk.Label(win, text="", bg=PANEL, fg=RED,
                               font=("Segoe UI", 8), wraplength=340, justify="left")
        error_label.pack(fill="x", padx=24, pady=(10, 0))

        def save():
            values = {label: widget.get().strip() for label, widget in widgets.items()}
            try:
                on_save(values)
            except (HotelError, ValueError, KeyError) as error:
                error_label.config(text=str(error))
                return
            win.destroy()
            self.show_page(self.current_page)

        footer = tk.Frame(win, bg=PANEL)
        footer.pack(fill="x", padx=24, pady=20)
        self.action_button(footer, "Save", save).pack(side="right")
        self.action_button(footer, "Cancel", win.destroy, False).pack(side="right", padx=8)
        win.bind("<Return>", lambda _event: save())
        win.update_idletasks()
        win.geometry(f"+{self.winfo_rootx()+210}+{self.winfo_rooty()+85}")

    def inform(self, message, error=False):
        self.notice.config(text=message, fg=RED if error else GREEN)

    def reservation_event(self, event, reservation):
        # Observer: the operations dashboard receives stay changes automatically.
        if event in ("checked out", "cancelled"):
            self.inform(f"{event.title()}: room {reservation.room.number} is ready for the next step.")

    # ---------- overview: front desk ----------

    def overview_page(self):
        self.heading(self.content, "Good day. Welcome to Morrow House.",
                     "A clear view of today's hotel operations.")
        reservations = self.hotel.list_reservations()
        room_count = len(self.rooms.list_rooms())
        occupied = sum(r.status == "Checked in" for r in reservations)
        booked = sum(r.status == "Booked" for r in reservations)
        available_today = len(self.rooms.available_rooms(date.today(), date.today() + timedelta(days=1)))

        stats = tk.Frame(self.content, bg=BG)
        stats.pack(fill="x")
        cards = [
            ("Rooms", room_count, "Across Standard, Deluxe and Suite"),
            ("Available tonight", available_today, "Based on current reservations"),
            ("Arrivals / booked", booked, "Reservations awaiting check-in"),
            ("In house", occupied, "Guests currently checked in"),
        ]
        for i, data in enumerate(cards):
            self.card(stats, *data).grid(row=0, column=i, sticky="nsew",
                                         padx=(0 if i == 0 else 10, 0))
            stats.grid_columnconfigure(i, weight=1, uniform="overview")

        lower = tk.Frame(self.content, bg=BG)
        lower.pack(fill="both", expand=True, pady=(22, 0))
        left = tk.Frame(lower, bg=PANEL, padx=18, pady=16,
                        highlightbackground=LINE, highlightthickness=1)
        left.pack(side="left", fill="both", expand=True, padx=(0, 12))
        tk.Label(left, text="Recent reservations", bg=PANEL, fg=PLUM,
                 font=("Georgia", 12, "bold")).pack(anchor="w", pady=(0, 12))
        recent = [
            (r.id, r.guest.name, r.room.number,
             r.check_in.strftime("%d %b"), r.check_out.strftime("%d %b"), r.status)
            for r in reservations[-7:]
        ]
        self.make_table(left, ("Reference", "Guest", "Room", "Arrival", "Departure", "Status"),
                        recent, height=8)

        right = tk.Frame(lower, bg=PLUM, padx=20, pady=18)
        right.pack(side="left", fill="y")
        tk.Label(right, text="FRONT DESK", bg=PLUM, fg="#E7D4B8",
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(right, text="The essentials,\none place.", bg=PLUM, fg="#FFF9EF",
                 font=("Georgia", 16, "bold"), justify="left").pack(anchor="w", pady=(8, 16))
        self.action_button(right, "＋ New reservation", self.new_reservation).pack(fill="x", pady=5)
        self.action_button(right, "＋ Register guest", self.new_guest, False).pack(fill="x", pady=5)
        self.action_button(right, "＋ Add room", self.new_room, False).pack(fill="x", pady=5)
        self.action_button(right, "Open guest portal", lambda: self.show_page("Guest Portal"), False).pack(fill="x", pady=5)

    # ---------- room management ----------

    def rooms_page(self):
        self.section_header(self.content, "Room directory",
                            "Room inventory, room categories and nightly rates.",
                            "＋ Add room", self.new_room)
        panel = tk.Frame(self.content, bg=PANEL, padx=16, pady=16,
                         highlightbackground=LINE, highlightthickness=1)
        panel.pack(fill="both", expand=True)
        rows = []
        for room in self.rooms.list_rooms():
            free = room.is_free(date.today(), date.today() + timedelta(days=1))
            rows.append((room.number, room.room_type, room.beds,
                         f"AED {room.rate:,.2f}", "Available" if free else "Occupied"))
        self.make_table(panel, ("Room", "Category", "Beds", "Rate / night", "Tonight"),
                        rows, height=14)
        note = tk.Label(self.content,
                        text="Room categories are created through the RoomFactory: Standard, Deluxe and Suite.",
                        bg=BG, fg=MUTED, font=("Segoe UI", 8, "italic"))
        note.pack(anchor="w", pady=(9, 0))

    def new_room(self):
        self.form_dialog("Add a room", [
            ("Room number", "entry", None, "", False),
            ("Room category", "choice", ["Standard", "Deluxe", "Suite"], "Standard", False),
            ("Custom rate per night (optional)", "entry", None, "", False),
        ], lambda values: self.rooms.add_room(
            values["Room number"], values["Room category"],
            float(values["Custom rate per night (optional)"])
            if values["Custom rate per night (optional)"] else None
        ))

    # ---------- guest directory ----------

    def guests_page(self):
        self.section_header(self.content, "Guest directory",
                            "Guest profiles registered by the front desk or through self-service.",
                            "＋ Add guest", self.new_guest)
        panel = tk.Frame(self.content, bg=PANEL, padx=16, pady=16,
                         highlightbackground=LINE, highlightthickness=1)
        panel.pack(fill="both", expand=True)
        rows = [(g.id, g.name, g.email or "—",
                 "Portal account" if g.password_hash else "Front desk profile")
                for g in self.hotel.guests.values()]
        self.make_table(panel, ("Guest ID", "Name", "Email", "Account type"), rows, height=14)

    def new_guest(self):
        def save(values):
            email = values["Email address"].strip()
            if not email or "@" not in email or "." not in email.rsplit("@", 1)[-1]:
                raise HotelError("Enter a valid email address so staff can confirm guest identity.")
            return self.hotel.add_guest(values["Guest name"], email)

        self.form_dialog("Register a guest", [
            ("Guest name", "entry", None, "", False),
            ("Email address", "entry", None, "", False),
        ], save)

    # ---------- reservations: front desk workflow ----------

    def reservations_page(self):
        self.section_header(self.content, "Reservations",
                            "Create stays, confirm identity and manage the guest journey.",
                            "＋ New reservation", self.new_reservation)
        actions = tk.Frame(self.content, bg=BG)
        actions.pack(fill="x", pady=(0, 12))
        panel = tk.Frame(self.content, bg=PANEL, padx=16, pady=16,
                         highlightbackground=LINE, highlightthickness=1)
        panel.pack(fill="both", expand=True)
        rows = [
            (r.id, r.guest.name, r.room.number, r.check_in.isoformat(),
             r.check_out.isoformat(), r.status, f"AED {r.total_price():,.2f}")
            for r in self.hotel.list_reservations()
        ]
        tree = self.make_table(panel, ("Reference", "Guest", "Room", "Check-in",
                                       "Check-out", "Status", "Total"), rows, height=12)
        self.action_button(actions, "Confirm check-in", lambda: self.staff_reservation_action(tree, "check_in"), False).pack(side="left", padx=(0, 7))
        self.action_button(actions, "Confirm check-out", lambda: self.staff_reservation_action(tree, "check_out"), False).pack(side="left", padx=7)
        self.action_button(actions, "Cancel reservation", lambda: self.staff_reservation_action(tree, "cancel"), False).pack(side="left", padx=7)

    def new_reservation(self):
        if not self.hotel.guests:
            messagebox.showinfo("No guests yet", "Register a guest before creating a reservation.", parent=self)
            self.new_guest()
            return
        if not self.rooms.list_rooms():
            messagebox.showinfo("No rooms", "Add a room before creating a reservation.", parent=self)
            return
        guests = [f"{g.id} - {g.name}" for g in self.hotel.guests.values()]
        room_numbers = [r.number for r in self.rooms.list_rooms()]
        self.form_dialog("Create a reservation", [
            ("Guest", "choice", guests, guests[0], False),
            ("Room", "choice", room_numbers, room_numbers[0], False),
            ("Check-in date (YYYY-MM-DD)", "entry", None, date.today().isoformat(), False),
            ("Number of nights", "entry", None, "1", False),
        ], self.save_staff_reservation)

    def save_staff_reservation(self, values):
        guest_id = values["Guest"].split(" - ", 1)[0]
        start = date.fromisoformat(values["Check-in date (YYYY-MM-DD)"])
        nights = int(values["Number of nights"])
        if nights < 1:
            raise ValueError("Number of nights must be at least 1.")
        reservation = self.hotel.reserve(
            guest_id, values["Room"], start, start + timedelta(days=nights)
        )
        self.inform(f"Reservation {reservation.id} created. Total: AED {reservation.total_price():,.2f}.")

    def staff_reservation_action(self, tree, action):
        selected = tree.selection()
        if not selected:
            self.inform("Select a reservation first.", error=True)
            return
        values = tree.item(selected[0], "values")
        reservation_id = values[0]
        if action == "cancel":
            try:
                self.hotel.cancel(reservation_id)
                self.inform(f"Reservation {reservation_id} cancelled.")
                self.show_page("Reservations")
            except HotelError as error:
                self.inform(str(error), error=True)
            return

        def confirm(values):
            email = values["Guest email"]
            self.hotel.confirm_guest_identity(reservation_id, email)
            getattr(self.hotel, action)(reservation_id)
            self.inform(f"{action.replace('_', ' ').title()} completed for {reservation_id}.")

        self.form_dialog(
            "Confirm guest identity",
            [("Guest email", "entry", None, "", False)],
            confirm
        )

    # ---------- guest self-service portal ----------

    def guest_portal_page(self):
        account = tk.Frame(self.content, bg=PLUM, padx=18, pady=15)
        account.pack(fill="x", pady=(0, 14))
        tk.Label(account, text="YOUR STAY, YOUR WAY", bg=PLUM, fg="#E8D6BA",
                 font=("Segoe UI", 8, "bold")).grid(row=0, column=0, sticky="w", columnspan=8)
        if self.current_guest is None:
            tk.Label(account, text="Create an account or sign in",
                     bg=PLUM, fg="#FFF9EF", font=("Georgia", 13, "bold")).grid(
                         row=1, column=0, sticky="w", padx=(0, 18), pady=(5, 0))
            self.guest_name_entry = ttk.Entry(account, width=18)
            self.guest_email_entry = ttk.Entry(account, width=23)
            self.guest_password_entry = ttk.Entry(account, width=18, show="*")
            for col, (label, widget) in enumerate([
                ("Full name (new guests)", self.guest_name_entry),
                ("Email", self.guest_email_entry),
                ("Password (8+ characters)", self.guest_password_entry),
            ], start=1):
                tk.Label(account, text=label, bg=PLUM, fg="#E8D6BA",
                         font=("Segoe UI", 8)).grid(row=1, column=col, sticky="w", padx=7)
                widget.grid(row=2, column=col, padx=7, pady=(4, 0), sticky="ew")
            self.action_button(account, "Register / Sign in", self.guest_account_action).grid(
                row=2, column=4, padx=(12, 0), sticky="ew")
        else:
            tk.Label(account, text=f"Welcome, {self.current_guest.name}",
                     bg=PLUM, fg="#FFF9EF", font=("Georgia", 14, "bold")).grid(
                         row=1, column=0, sticky="w", pady=(5, 0))
            tk.Label(account, text=f"{self.current_guest.email}  •  Guest ID {self.current_guest.id}",
                     bg=PLUM, fg="#E8D6BA", font=("Segoe UI", 9)).grid(
                         row=2, column=0, sticky="w", pady=(2, 0))
            self.action_button(account, "Sign out", self.guest_sign_out, False).grid(
                row=1, column=4, rowspan=2, sticky="e", padx=12)
        for col in range(1, 5):
            account.grid_columnconfigure(col, weight=1)

        split = tk.Frame(self.content, bg=BG)
        split.pack(fill="both", expand=True)
        left = tk.Frame(split, bg=PANEL, padx=16, pady=15,
                        highlightbackground=LINE, highlightthickness=1)
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))
        tk.Label(left, text="Find your room", bg=PANEL, fg=PLUM,
                 font=("Georgia", 13, "bold")).pack(anchor="w")
        tk.Label(left, text="Choose your arrival date and length of stay.",
                 bg=PANEL, fg=MUTED, font=("Segoe UI", 8)).pack(anchor="w", pady=(3, 10))
        search = tk.Frame(left, bg=PANEL)
        search.pack(fill="x", pady=(0, 10))
        tk.Label(search, text="Check-in", bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 8, "bold")).grid(row=0, column=0, sticky="w")
        self.portal_date_entry = ttk.Entry(search, width=14)
        self.portal_date_entry.insert(0, self.portal_start.isoformat())
        self.portal_date_entry.grid(row=1, column=0, padx=(0, 10), pady=4)
        tk.Label(search, text="Nights", bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 8, "bold")).grid(row=0, column=1, sticky="w")
        self.portal_nights_entry = ttk.Entry(search, width=7)
        self.portal_nights_entry.insert(0, "1")
        self.portal_nights_entry.grid(row=1, column=1, padx=(0, 10), pady=4)
        self.action_button(search, "Search rooms", self.search_portal_rooms).grid(
            row=1, column=2, padx=6, pady=4)

        self.available_tree = self.make_table(
            left, ("Room", "Category", "Beds", "Per night", "Estimated total"), [],
            height=7
        )
        self.action_button(left, "Reserve selected room", self.reserve_portal_room).pack(
            anchor="e", pady=(10, 0))

        right = tk.Frame(split, bg=PANEL, padx=16, pady=15,
                         highlightbackground=LINE, highlightthickness=1)
        right.pack(side="left", fill="both", expand=True)
        tk.Label(right, text="My reservations", bg=PANEL, fg=PLUM,
                 font=("Georgia", 13, "bold")).pack(anchor="w")
        tk.Label(right, text="Your bookings and stay status.",
                 bg=PANEL, fg=MUTED, font=("Segoe UI", 8)).pack(anchor="w", pady=(3, 10))
        self.guest_reservation_tree = self.make_table(
            right, ("Reference", "Room", "Arrival", "Departure", "Status", "Total"), [],
            height=7
        )
        actions = tk.Frame(right, bg=PANEL)
        actions.pack(fill="x", pady=(10, 0))
        self.action_button(actions, "Check in", lambda: self.guest_reservation_action("check_in"), False).pack(side="left", padx=(0, 5))
        self.action_button(actions, "Check out", lambda: self.guest_reservation_action("check_out"), False).pack(side="left", padx=5)
        self.action_button(actions, "Cancel", lambda: self.guest_reservation_action("cancel"), False).pack(side="left", padx=5)

        self.search_portal_rooms()
        self.refresh_guest_bookings()

    def guest_account_action(self):
        name = self.guest_name_entry.get().strip()
        email = self.guest_email_entry.get().strip().casefold()
        password = self.guest_password_entry.get()
        try:
            existing = self.hotel.find_guest_by_email(email)
            if existing and existing.password_hash:
                guest = self.hotel.authenticate_guest(email, password)
                message = f"Signed in as {guest.name}."
            else:
                guest = self.hotel.register_guest(name, email, password)
                message = f"Guest account activated for {guest.name}."
        except HotelError as error:
            self.inform(str(error), error=True)
            return
        self.current_guest = guest
        self.inform(message)
        self.show_page("Guest Portal")

    def guest_sign_out(self):
        self.current_guest = None
        self.inform("You have signed out.")
        self.show_page("Guest Portal")

    def search_portal_rooms(self):
        if not hasattr(self, "available_tree"):
            return
        try:
            start = date.fromisoformat(self.portal_date_entry.get().strip())
            nights = int(self.portal_nights_entry.get().strip())
            if nights < 1:
                raise ValueError("Number of nights must be at least 1.")
            end = start + timedelta(days=nights)
            rooms = self.rooms.available_rooms(start, end)
        except (ValueError, HotelError) as error:
            self.inform(str(error), error=True)
            return

        self.portal_start, self.portal_end = start, end
        self.portal_rooms = {room.number: room for room in rooms}
        self.available_tree.delete(*self.available_tree.get_children())
        for room in rooms:
            total = self.hotel.pricing.total(room, start, end)
            self.available_tree.insert(
                "", "end", iid=room.number,
                values=(room.number, room.room_type, room.beds,
                        f"AED {room.rate:,.2f}", f"AED {total:,.2f}")
            )
        if not rooms:
            self.inform("No rooms are available for those dates.", error=True)
        else:
            self.inform(f"{len(rooms)} room(s) available for {nights} night(s).")

    def reserve_portal_room(self):
        if self.current_guest is None:
            self.inform("Register or sign in before making a reservation.", error=True)
            return
        selected = self.available_tree.selection()
        if not selected:
            self.inform("Select an available room first.", error=True)
            return
        room_number = selected[0]
        try:
            reservation = self.hotel.reserve(
                self.current_guest.id, room_number, self.portal_start, self.portal_end
            )
        except HotelError as error:
            self.inform(str(error), error=True)
            self.search_portal_rooms()
            return
        self.inform(
            f"Reservation {reservation.id} confirmed. Total: AED {reservation.total_price():,.2f}."
        )
        self.show_page("Guest Portal")

    def refresh_guest_bookings(self):
        if not hasattr(self, "guest_reservation_tree"):
            return
        self.guest_reservation_tree.delete(*self.guest_reservation_tree.get_children())
        if self.current_guest is None:
            return
        for reservation in self.hotel.list_reservations():
            if reservation.guest.id != self.current_guest.id:
                continue
            self.guest_reservation_tree.insert(
                "", "end", iid=reservation.id,
                values=(reservation.id, reservation.room.number,
                        reservation.check_in.isoformat(), reservation.check_out.isoformat(),
                        reservation.status, f"AED {reservation.total_price():,.2f}")
            )

    def guest_reservation_action(self, action):
        if self.current_guest is None:
            self.inform("Sign in to manage your reservations.", error=True)
            return
        selected = self.guest_reservation_tree.selection()
        if not selected:
            self.inform("Select one of your reservations first.", error=True)
            return
        reservation_id = selected[0]
        try:
            if action == "cancel":
                reservation = self.hotel.guest_cancel(reservation_id, self.current_guest.id)
                self.inform(f"Reservation {reservation.id} cancelled.")
            elif action == "check_in":
                reservation = self.hotel.guest_check_in(
                    reservation_id, self.current_guest.id, self.current_guest.email
                )
                self.inform(f"Welcome, {reservation.guest.name}. Check-in confirmed for room {reservation.room.number}.")
            else:
                reservation = self.hotel.guest_check_out(
                    reservation_id, self.current_guest.id, self.current_guest.email
                )
                self.inform(f"Check-out completed. Total: AED {reservation.total_price():,.2f}.")
        except HotelError as error:
            self.inform(str(error), error=True)
            return
        self.show_page("Guest Portal")

    # ---------- manager workspace ----------

    def manager_page(self):
        self.heading(self.content, "Manager workspace",
                     "Set the pricing strategy for new reservations and review hotel activity.")
        current = self.hotel.pricing.name
        settings = tk.Frame(self.content, bg=PLUM, padx=20, pady=18)
        settings.pack(fill="x", pady=(0, 16))
        tk.Label(settings, text="PRICING STRATEGY", bg=PLUM, fg="#E8D6BA",
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(settings, text="Choose how new stays are priced",
                 bg=PLUM, fg="#FFF9EF", font=("Georgia", 14, "bold")).pack(anchor="w", pady=(5, 9))
        row = tk.Frame(settings, bg=PLUM)
        row.pack(fill="x")
        self.pricing_choice = ttk.Combobox(
            row, state="readonly", width=64,
            values=[plan.name for plan in PRICING_PLANS]
        )
        self.pricing_choice.set(current)
        self.pricing_choice.pack(side="left", padx=(0, 10), ipady=3)
        self.action_button(row, "Apply to new reservations", self.save_pricing).pack(side="left")
        tk.Label(settings, text="Existing reservations keep the price plan selected when they were created.",
                 bg=PLUM, fg="#E8D6BA", font=("Segoe UI", 8, "italic")).pack(anchor="w", pady=(10, 0))

        reservations = self.hotel.list_reservations()
        total_revenue = sum(r.total_price() for r in reservations
                            if r.status == "Checked out")
        booked_value = sum(r.total_price() for r in reservations
                           if r.status in ("Booked", "Checked in"))
        stats = tk.Frame(self.content, bg=BG)
        stats.pack(fill="x")
        data = [
            ("Total rooms", len(self.rooms.list_rooms()), "Hotel inventory"),
            ("Guest profiles", len(self.hotel.guests), "Registered guests"),
            ("Reservations", len(reservations), "All reservation records"),
            ("Completed stays", f"AED {total_revenue:,.0f}", "Recorded completed-stay value"),
            ("Active booking value", f"AED {booked_value:,.0f}", "Booked and checked-in stays"),
        ]
        for i, item in enumerate(data):
            self.card(stats, *item).grid(row=0, column=i, sticky="nsew",
                                         padx=(0 if i == 0 else 8, 0))
            stats.grid_columnconfigure(i, weight=1, uniform="manager")

        info = tk.Frame(self.content, bg=PANEL, padx=18, pady=16,
                        highlightbackground=LINE, highlightthickness=1)
        info.pack(fill="both", expand=True, pady=(18, 0))
        tk.Label(info, text="Available pricing plans", bg=PANEL, fg=PLUM,
                 font=("Georgia", 12, "bold")).pack(anchor="w", pady=(0, 10))
        descriptions = [
            "Flat Rate — room rate multiplied by the number of nights.",
            "Weekend Rate — adds 25% to Friday and Saturday nights.",
            "Long Stay — gives 10% off stays of seven nights or more.",
        ]
        for description in descriptions:
            tk.Label(info, text="•  " + description, bg=PANEL, fg=TEXT,
                     font=("Segoe UI", 9)).pack(anchor="w", pady=4)

    def save_pricing(self):
        selected = self.pricing_choice.get()
        plan = next((plan for plan in PRICING_PLANS if plan.name == selected), None)
        if plan is None:
            self.inform("Choose a valid pricing plan.", error=True)
            return
        self.hotel.pricing = plan
        self.inform(f"{plan.name} will be used for new reservations.")
        self.show_page("Manager")


if __name__ == "__main__":
    HotelApp().mainloop()
