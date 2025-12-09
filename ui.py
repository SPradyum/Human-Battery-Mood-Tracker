import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime, date

from models import DEFAULT_CATEGORIES, ENERGY_LABELS, Session
from database import init_db, insert_session, fetch_sessions_by_date
from analytics import compute_daily_summary, qualitative_energy_comment


ACCENT_COLOR = "#00c4b4"      # neon aqua
ACCENT_DARK = "#009c8f"
CARD_COLOR = "#161b22"        # panel background
BG_COLOR = "#0d1117"          # window background


class EnergyTrackerUI(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color=BG_COLOR)
        self.parent = parent
        self.pack(fill="both", expand=True, padx=10, pady=10)

        init_db()
        self.current_date = date.today()

        self.build_layout()
        self.refresh_day_view()

    # ---------------- UI LAYOUT ---------------- #

    def build_layout(self):
        # Title Bar
        title_bar = ctk.CTkFrame(self, height=80, fg_color=BG_COLOR)
        title_bar.pack(fill="x", pady=(0, 10))

        title = ctk.CTkLabel(
            title_bar,
            text="⚡ HUMAN ENERGY & MOOD TRACKER ⚡",
            font=("Segoe UI", 32, "bold"),
            text_color=ACCENT_COLOR,
        )
        title.place(relx=0.5, rely=0.5, anchor="center")

        # Main Grid Container
        top_row = ctk.CTkFrame(self, fg_color=BG_COLOR)
        top_row.pack(fill="both", expand=True)
        top_row.grid_columnconfigure(0, weight=1)
        top_row.grid_columnconfigure(1, weight=1)

        # Left — Activity Logger (Card)
        self.logger_frame = ctk.CTkFrame(top_row, corner_radius=18, fg_color=CARD_COLOR)
        self.logger_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.build_logger(self.logger_frame)

        # Right — Overview (Card)
        self.overview_frame = ctk.CTkFrame(top_row, corner_radius=18, fg_color=CARD_COLOR)
        self.overview_frame.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.build_overview(self.overview_frame)

        # Bottom — Sessions List (Card)
        self.sessions_frame = ctk.CTkFrame(self, corner_radius=18, fg_color=CARD_COLOR)
        self.sessions_frame.pack(fill="both", expand=True, padx=10, pady=(5, 0))
        self.build_sessions_list(self.sessions_frame)

    # ---------------- LOGGER PANEL ---------------- #

    def build_logger(self, parent):
        ctk.CTkLabel(parent, text="📝 Log Activity", font=("Segoe UI", 20, "bold"), text_color=ACCENT_COLOR)\
            .pack(anchor="w", padx=10, pady=(12, 5))

        # Date input
        date_row = ctk.CTkFrame(parent, fg_color=CARD_COLOR)
        date_row.pack(fill="x", padx=10)
        ctk.CTkLabel(date_row, text="Date:", text_color="white").grid(row=0, column=0, sticky="w")
        self.date_entry = ctk.CTkEntry(date_row, width=120)
        self.date_entry.insert(0, self.current_date.isoformat())
        self.date_entry.grid(row=0, column=1, padx=(5, 0))

        # Activity name
        ctk.CTkLabel(parent, text="Activity:", text_color="white").pack(anchor="w", padx=10, pady=(6, 0))
        self.activity_entry = ctk.CTkEntry(parent, placeholder_text="e.g. Gym, Coding, Gaming")
        self.activity_entry.pack(fill="x", padx=10, pady=(0, 6))

        # Category
        ctk.CTkLabel(parent, text="Category:", text_color="white").pack(anchor="w", padx=10)
        self.category_var = ctk.StringVar(value=DEFAULT_CATEGORIES[0])
        self.category_menu = ctk.CTkOptionMenu(
            parent, variable=self.category_var, values=DEFAULT_CATEGORIES,
            fg_color=ACCENT_COLOR, button_color=ACCENT_DARK
        )
        self.category_menu.pack(fill="x", padx=10, pady=(0, 6))

        # Time inputs
        time_row = ctk.CTkFrame(parent, fg_color=CARD_COLOR)
        time_row.pack(fill="x", padx=10, pady=4)
        ctk.CTkLabel(time_row, text="Start (HH:MM):", text_color="white").grid(row=0, column=0)
        self.start_entry = ctk.CTkEntry(time_row, width=80)
        self.start_entry.insert(0, "10:00")
        self.start_entry.grid(row=1, column=0)

        ctk.CTkLabel(time_row, text="End (HH:MM):", text_color="white").grid(row=0, column=1, padx=(8, 0))
        self.end_entry = ctk.CTkEntry(time_row, width=80)
        self.end_entry.insert(0, "11:00")
        self.end_entry.grid(row=1, column=1, padx=(8, 0))

        # Energy impact
        ctk.CTkLabel(
            parent,
            text="Energy impact:",
            text_color="white",
        ).pack(anchor="w", padx=10, pady=(6, 0))

        self.energy_var = ctk.IntVar(value=0)
        energy_row = ctk.CTkFrame(parent, fg_color=CARD_COLOR)
        energy_row.pack(fill="x", padx=10)

        for val in [-2, -1, 0, 1, 2]:
            ctk.CTkRadioButton(
                energy_row, text=f"{val} ({ENERGY_LABELS[val]})",
                variable=self.energy_var, value=val, text_color="white",
                border_color=ACCENT_COLOR, hover_color=ACCENT_COLOR
            ).pack(anchor="w")

        # Mood sliders
        mood_row = ctk.CTkFrame(parent, fg_color=CARD_COLOR)
        mood_row.pack(fill="x", padx=10, pady=(6, 0))

        ctk.CTkLabel(mood_row, text="Mood before:", text_color="white").grid(row=0, column=0)
        self.mood_before = ctk.CTkSlider(mood_row, from_=1, to=10, number_of_steps=9)
        self.mood_before.set(5)
        self.mood_before.grid(row=1, column=0, sticky="ew")

        ctk.CTkLabel(mood_row, text="Mood after:", text_color="white").grid(row=0, column=1)
        self.mood_after = ctk.CTkSlider(mood_row, from_=1, to=10, number_of_steps=9)
        self.mood_after.set(5)
        self.mood_after.grid(row=1, column=1, sticky="ew")

        # Notes
        ctk.CTkLabel(parent, text="Notes:", text_color="white").pack(anchor="w", padx=10, pady=(6, 0))
        self.notes_box = ctk.CTkTextbox(parent, height=60)
        self.notes_box.pack(fill="x", padx=10, pady=(0, 8))

        # Save button
        save_btn = ctk.CTkButton(
            parent,
            text="💾 SAVE SESSION",
            fg_color=ACCENT_COLOR,
            hover_color=ACCENT_DARK,
            font=("Segoe UI", 15, "bold"),
            command=self.on_save_session,
        )
        save_btn.pack(pady=(0, 12), padx=10)

    # ---------------- OVERVIEW PANEL ---------------- #

    def build_overview(self, parent):
        ctk.CTkLabel(parent, text="📊 Daily Overview", font=("Segoe UI", 20, "bold"), text_color=ACCENT_COLOR)\
            .pack(anchor="w", padx=10, pady=(12, 5))

        self.date_label = ctk.CTkLabel(parent, text="", font=("Segoe UI", 13), text_color="white")
        self.date_label.pack(anchor="w", padx=10)

        self.summary_energy = ctk.CTkLabel(parent, text="Net Energy: 0", font=("Segoe UI", 18, "bold"))
        self.summary_energy.pack(anchor="w", padx=10, pady=(6, 0))

        self.summary_time = ctk.CTkLabel(parent, text="Total Time: 0 min", font=("Segoe UI", 13), text_color="white")
        self.summary_time.pack(anchor="w", padx=10)

        self.summary_mood = ctk.CTkLabel(parent, text="Average mood: -", font=("Segoe UI", 13), text_color="white")
        self.summary_mood.pack(anchor="w", padx=10)

        self.summary_comment = ctk.CTkLabel(parent, text="", font=("Segoe UI", 12),
                                            wraplength=350, justify="left", text_color="#d4d4d4")
        self.summary_comment.pack(anchor="w", padx=10, pady=(6, 4))

        ctk.CTkLabel(parent, text="Energy by Category:", text_color=ACCENT_COLOR, font=("Segoe UI", 14, "bold"))\
            .pack(anchor="w", padx=10, pady=(8, 0))

        self.category_box = ctk.CTkTextbox(parent, height=140)
        self.category_box.pack(fill="both", expand=True, padx=10, pady=(4, 10))
        self.category_box.insert("end", "No data yet.\n")
        self.category_box.configure(state="disabled")

    # ---------------- SESSIONS LIST PANEL ---------------- #

    def build_sessions_list(self, parent):
        row = ctk.CTkFrame(parent, fg_color=CARD_COLOR)
        row.pack(fill="x")
        ctk.CTkLabel(row, text="📅 Sessions for Selected Day", font=("Segoe UI", 18, "bold"),
                     text_color=ACCENT_COLOR).pack(anchor="w", padx=10, pady=(10, 5))

        change = ctk.CTkFrame(parent, fg_color=CARD_COLOR)
        change.pack(fill="x", padx=10)

        ctk.CTkLabel(change, text="Change date:", text_color="white").grid(row=0, column=0, sticky="w")
        self.change_date_entry = ctk.CTkEntry(change, width=120)
        self.change_date_entry.insert(0, self.current_date.isoformat())
        self.change_date_entry.grid(row=0, column=1, padx=(5, 5))

        ctk.CTkButton(change, text="Go →", width=60, fg_color=ACCENT_COLOR, hover_color=ACCENT_DARK,
                      command=self.on_change_date).grid(row=0, column=2)

        self.sessions_box = ctk.CTkTextbox(parent, height=180)
        self.sessions_box.pack(fill="both", expand=True, padx=10, pady=(8, 10))
        self.sessions_box.configure(state="disabled")

    # ---------------- EVENT HANDLERS ---------------- #

    def on_change_date(self):
        try:
            self.current_date = datetime.fromisoformat(self.change_date_entry.get().strip()).date()
        except:
            messagebox.showerror("Error", "Use YYYY-MM-DD")
            return
        self.date_entry.delete(0, "end")
        self.date_entry.insert(0, self.current_date.isoformat())
        self.refresh_day_view()

    def on_save_session(self):
        try:
            d = datetime.fromisoformat(self.date_entry.get()).date()
        except:
            messagebox.showerror("Error", "Invalid date")
            return

        name = self.activity_entry.get().strip()
        if not name:
            messagebox.showwarning("Empty", "Enter activity name")
            return

        try:
            start = datetime.strptime(self.start_entry.get(), "%H:%M")
            end = datetime.strptime(self.end_entry.get(), "%H:%M")
        except:
            messagebox.showerror("Error", "Use HH:MM format")
            return

        if end <= start:
            messagebox.showerror("Error", "End must be after Start")
            return

        duration = int((end - start).total_seconds() // 60)

        session = Session(
            id=None,
            activity_name=name,
            category=self.category_var.get(),
            session_date=d,
            start_time=self.start_entry.get(),
            end_time=self.end_entry.get(),
            duration_minutes=duration,
            energy_effect=self.energy_var.get(),
            mood_before=int(round(self.mood_before.get())),
            mood_after=int(round(self.mood_after.get())),
            notes=self.notes_box.get("0.0", "end").strip(),
        )

        insert_session(session)
        messagebox.showinfo("Saved", "Session added successfully.")
        self.refresh_day_view()

    # ---------------- DAILY REFRESH ---------------- #

    def refresh_day_view(self):
        sessions = fetch_sessions_by_date(self.current_date)
        summary = compute_daily_summary(sessions)

        self.date_label.configure(text=f"Date: {self.current_date}")

        total_minutes = summary["total_minutes"]
        net_energy = summary["net_energy"]

        # Dynamic energy color
        if net_energy > 100:
            color = "#00ff9d"
        elif net_energy > 0:
            color = "#a1ffce"
        elif net_energy > -100:
            color = "#ffd369"
        else:
            color = "#ff5c5c"

        self.summary_energy.configure(text=f"Net Energy: {net_energy}", text_color=color)
        self.summary_time.configure(text=f"Total Time: {total_minutes} min")

        if summary["avg_mood_before"] is None:
            self.summary_mood.configure(text="Average Mood: -")
        else:
            self.summary_mood.configure(
                text=f"Mood: {summary['avg_mood_before']:.1f} → {summary['avg_mood_after']:.1f}"
            )

        # Text comment
        self.summary_comment.configure(text=qualitative_energy_comment(net_energy))

        # Category box
        self.category_box.configure(state="normal")
        self.category_box.delete("0.0", "end")
        for c, val in summary["category_energy"].items():
            self.category_box.insert("end", f"{c} → {val}\n")
        if not summary["category_energy"]:
            self.category_box.insert("end", "No activity yet.\n")
        self.category_box.configure(state="disabled")

        # Sessions display
        self.sessions_box.configure(state="normal")
        self.sessions_box.delete("0.0", "end")
        if not sessions:
            self.sessions_box.insert("end", "No sessions logged.\n")
        else:
            for s in sessions:
                self.sessions_box.insert(
                    "end", f"🕒 {s.start_time}-{s.end_time} | {s.activity_name} "
                           f"({s.category}) | {s.duration_minutes} min | E {s.energy_effect:+d} | "
                           f"Mood {s.mood_before}→{s.mood_after}\n"
                )
                if s.notes:
                    self.sessions_box.insert("end", f"  💬 {s.notes}\n")
                self.sessions_box.insert("end", "\n")
        self.sessions_box.configure(state="disabled")
