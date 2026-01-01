import customtkinter as ctk
from datetime import datetime, timedelta
import json, os
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import sys

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS  # PyInstaller temp folder
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# ---------------- CONFIG ----------------
ctk.set_default_color_theme("blue")
ctk.set_appearance_mode("light")

DATA_FILE = "habit_data_2026.json"
YEAR = 2026

HABITS = [
    "Journaling", "Exercise", "Repository",
    "SkinCare", "Study for 3 hours", "Bath", "VibeCode / Code"
]

LIGHT = {"bg": "#A0D2EB", "card": "#FFFFFF", "accent": "#1A53FF", "text": "#1C1C1C"}
DARK  = {"bg": "#0F172A", "card": "#020617", "accent": "#38BDF8", "text": "#E5E7EB"}


class MomentumEngine(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Momentum Engine 2026")
        self.geometry("1200x850")

        self.after_id = None
        self.data = self.load_data()

        settings = self.load_settings()
        self.mode = settings.get("theme", "light")
        self.theme = DARK if self.mode == "dark" else LIGHT
        ctk.set_appearance_mode(self.mode)


        self.graph_range = "Weekly"
        self.selected_week = datetime.now().isocalendar().week
        self.selected_month = datetime.now().month
        self.show_date_in_week = True

        # settings = self.data.get("_settings", {})
        self.ensure_today()

        self.build_layout()
        self.show_today()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    # ---------- DATA ----------
    def load_data(self):
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE) as f:
                return json.load(f)
        return {}

    def save_data(self):
        with open("habit_data_2026.json", "w") as f:
            json.dump(self.data, f, indent=4)

    def get_today_key(self):
        return datetime.now().strftime("%Y-%m-%d")

    def ensure_today(self):
        today = self.get_today_key()
        if today not in self.data:
            # This is the "Reset": creating a fresh dictionary for the new day
            self.data[today] = {
                "habits": {h: False for h in HABITS},
                "tasks": []
            }
            self.save_data()

    # ---------- UI ----------
    def build_layout(self):
        self.configure(fg_color=self.theme["bg"])
        self.grid_columnconfigure(1, weight=1)

        self.sidebar = ctk.CTkFrame(self, width=260, fg_color=self.theme["bg"])
        self.sidebar.grid(row=0, column=0, sticky="ns")

        self.main = ctk.CTkFrame(self, fg_color=self.theme["bg"])
        self.main.grid(row=0, column=1, sticky="nsew")

        self.card = ctk.CTkFrame(self.main, fg_color=self.theme["card"], corner_radius=30)
        self.card.pack(fill="both", expand=True, padx=40, pady=40)

        self.build_sidebar()

    def build_sidebar(self):
        for w in self.sidebar.winfo_children():
            w.destroy()

        ctk.CTkLabel(self.sidebar, text="2026",
                     font=("Georgia", 48, "bold"),
                     text_color=self.theme["accent"]).pack(pady=(30, 10))

        ctk.CTkButton(self.sidebar, text="Today", command=self.show_today).pack(fill="x", padx=20, pady=6)
        ctk.CTkButton(self.sidebar, text="Progress", command=self.show_progress).pack(fill="x", padx=20, pady=6)

        self.range_menu = ctk.CTkOptionMenu(
            self.sidebar,
            values=["Weekly", "Monthly", "Yearly"],
            command=self.change_range
        )
        self.range_menu.set(self.graph_range)
        self.range_menu.pack(padx=20, pady=(30, 6), fill="x")

        if self.graph_range == "Weekly":
            ctk.CTkOptionMenu(
                self.sidebar,
                values=[str(i) for i in range(1, 53)],
                command=self.change_week
            ).pack(padx=20, pady=5, fill="x")

            ctk.CTkSwitch(
                self.sidebar,
                text="Don't Show Date",
                command=self.toggle_week_date
            ).pack(pady=6)

        if self.graph_range == "Monthly":
            months = [datetime(2026, m, 1).strftime("%B") for m in range(1, 13)]
            ctk.CTkOptionMenu(
                self.sidebar,
                values=months,
                command=self.change_month
            ).pack(padx=20, pady=6, fill="x")

        ctk.CTkButton(
            self.sidebar,
            text="Toggle Mode",
            command=self.toggle_mode
        ).pack(padx=20, pady=30, fill="x")

    # ---------- TOGGLES ----------
    def toggle_mode(self):
        self.mode = "dark" if self.mode == "light" else "light"
        self.theme = DARK if self.mode == "dark" else LIGHT
        ctk.set_appearance_mode(self.mode)
        self.save_settings()
        self.build_layout()
        self.show_today()


    def toggle_week_date(self):
        self.show_date_in_week = not self.show_date_in_week
        self.show_progress()

    def save_settings(self):
        self.data["_settings"] = {
            "theme": self.mode
        }
        self.save_data()

    # ---------- TODAY ----------
    def show_today(self):
        self.clear_card()

        today = self.get_today_key()
        self.ensure_today()

        ctk.CTkLabel(
            self.card,
            text=datetime.now().strftime("%A, %d %B"),
            font=("Arial", 40),
            text_color=self.theme["text"]
        ).pack(anchor="w", padx=40, pady=(20, 5))

        ctk.CTkLabel(
            self.card,
            text="Today's Focus",
            font=("Georgia", 36, "bold"),
            text_color=self.theme["accent"]
        ).pack(anchor="w", padx=40, pady=(0, 20))

        for h in HABITS:
            cb = ctk.CTkCheckBox(
            self.card,
            text=h,
            font=("Georgia", 16),   # TEXT SIZE
            checkbox_width=28,            # BOX SIZE
            checkbox_height=28,
            corner_radius=14,
            command=lambda x=h: self.toggle_habit(x)
        )

            if self.data[today]["habits"].get(h, False):
                cb.select()
            cb.pack(anchor="w", padx=50, pady=4)

        self.task_box = ctk.CTkScrollableFrame(self.card, height=200)
        self.task_box.pack(fill="x", padx=40, pady=(10,10))
        self.render_tasks()

        entry_row = ctk.CTkFrame(self.card, fg_color="transparent")
        entry_row.pack(fill="x", padx=40)

        self.task_entry = ctk.CTkEntry(entry_row, placeholder_text="Quick task…")
        self.task_entry.pack(side="left", fill="x", expand=True)

        ctk.CTkButton(entry_row, text="Add", command=self.add_task).pack(side="left", padx=10)
        

    # ---------- TASKS ----------
    def render_tasks(self):
        today = self.get_today_key()
        self.ensure_today()
        for w in self.task_box.winfo_children():
            w.destroy()
        for i, t in enumerate(self.data[today]["tasks"]):
            row = ctk.CTkFrame(self.task_box)
            row.pack(fill="x", pady=4)
            cb = ctk.CTkCheckBox(
                row,
                text=t["text"],
                command=lambda x=i: self.toggle_task(x)
            )
            if t["done"]:
                cb.select()
            cb.pack(side="left", padx=6)
            ctk.CTkButton(
                row, text="DEL", width=40,
                command=lambda x=i: self.delete_task(x)
            ).pack(side="right")

    def toggle_task(self, i):
        today = self.get_today_key()
        self.ensure_today()
        self.data[today]["tasks"][i]["done"] = not self.data[today]["tasks"][i]["done"]
        self.save_data()


    def delete_task(self, i):
        today = self.get_today_key()
        self.ensure_today()
        self.data[today]["tasks"].pop(i)
        self.save_data()
        self.render_tasks()


    def toggle_habit(self, habit_name):
        today = self.get_today_key()
        # Toggle the boolean value
        current_status = self.data[today]["habits"].get(habit_name, False)
        self.data[today]["habits"][habit_name] = not current_status
        
        # IMPORTANT: You must call the save function here!
        self.save_data() 
        # Refresh sidebar if you have a streak counter there
        self.update_sidebar() 

    def add_task(self):
        text = self.task_entry.get().strip()
        if text:
            today = self.get_today_key()
            self.data[today]["tasks"].append({"text": text, "done": False})
            self.save_data() # Save the new task to the JSON file
            self.task_entry.delete(0, 'end')
            self.render_tasks()

    # ---------- PROGRESS ----------
    def change_range(self, v):
        self.graph_range = v
        self.build_sidebar()
        self.show_progress()

    def change_week(self, v):
        self.selected_week = int(v)
        self.show_progress()

    def change_month(self, name):
        self.selected_month = datetime.strptime(name, "%B").month
        self.show_progress()

    def show_progress(self):
        self.clear_card()
        ctk.CTkLabel(self.card,
                     text=f"{self.graph_range} View",
                     font=("Georgia", 28, "bold"),
                     text_color=self.theme["accent"]).pack(pady=20)

        if self.graph_range == "Weekly":
            self.render_weekly()
        elif self.graph_range == "Monthly":
            self.render_monthly()
        else:
            self.render_yearly()

    # ---------- GRAPHS ----------
    def render_weekly(self):
        labels, values = [], []
        for i in range(7):
            d = datetime.fromisocalendar(YEAR, self.selected_week, i + 1)
            key = d.strftime("%Y-%m-%d")
            labels.append(d.strftime("%a %d") if self.show_date_in_week else d.strftime("%a"))
            values.append(sum(self.data.get(key, {}).get("habits", {}).values()))
        self.draw_plot(labels, values)

    def load_settings(self):
        if "_settings" not in self.data:
            self.data["_settings"] = {"theme": "light"}
        return self.data["_settings"]


    def render_monthly(self):
        first = datetime(YEAR, self.selected_month, 1)
        days = (datetime(YEAR, self.selected_month + 1, 1) - first).days \
            if self.selected_month < 12 else 31

        values = []
        for i in range(days):
            d = first + timedelta(days=i)
            values.append(sum(self.data.get(d.strftime("%Y-%m-%d"), {}).get("habits", {}).values()))

        fig, ax = plt.subplots(figsize=(9, 3))
        ax.imshow([values], cmap="Blues", aspect="auto")
        ax.set_yticks([])
        ax.set_xticks(range(days))
        ax.set_xticklabels(range(1, days + 1), fontsize=7)
        ax.set_title(first.strftime("%B %Y"))
        self.embed(fig)

    def render_yearly(self):
        months = range(1, 13)
        vals = []

        for m in months:
            total, count = 0, 0

            for k, v in self.data.items():
                # 🛑 skip settings or invalid keys
                if k.startswith("_"):
                    continue

                try:
                    dt = datetime.strptime(k, "%Y-%m-%d")
                except ValueError:
                    continue

                if dt.year == YEAR and dt.month == m:
                    total += sum(v.get("habits", {}).values())
                    count += 1

            vals.append(total / count if count else 0)

        self.draw_plot(months, vals, fill=True)


    def draw_plot(self, x, y, fill=False):
        fig, ax = plt.subplots(figsize=(7, 3))
        ax.plot(x, y, linewidth=2.5)
        if fill:
            ax.fill_between(x, y, alpha=0.3)
        ax.spines[:].set_visible(False)
        self.embed(fig)

    def embed(self, fig):
        canvas = FigureCanvasTkAgg(fig, master=self.card)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=30, pady=10)

    def clear_card(self):
        for w in self.card.winfo_children():
            w.destroy()

    def on_close(self):
        try:
            self.after_cancel(self.after_id)
        except:
            pass
        self.save_data()
        self.quit()
        self.destroy()



if __name__ == "__main__":
    MomentumEngine().mainloop()
