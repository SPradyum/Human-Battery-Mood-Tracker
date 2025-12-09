import customtkinter as ctk
from ui import EnergyTrackerUI


def main():
    ctk.set_appearance_mode("dark")       # "light", "dark", "system"
    ctk.set_default_color_theme("blue")   # accent color

    app = ctk.CTk()
    app.title("Human Energy & Mood Tracker")
    app.geometry("1100x700")
    app.minsize(900, 600)

    EnergyTrackerUI(app)

    app.mainloop()


if __name__ == "__main__":
    main()
