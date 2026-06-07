import customtkinter as ctk
import pandas as pd
import os
import math
from datetime import date, timedelta, datetime
from tkinter import messagebox


ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue") 

COLORS = {
    "bg": "#000000",
    "surface": "#1E1E1E",
    "primary": "#E91E63",
    "secondary": "#FBC02D",
    "success": "#2ed573",
    "success_dark": "#25ac5c",
    "danger": "#ff4757",
    "danger_dark": "#d63b49",
    "text_main": "#FFFFFF",
    "text_dim": "#E0E0E0",
    "bar_bg": "#333333",
    "bar_fill": "#00E5FF"
}


class CSVEngine:
    def __init__(self):
        self.hunter_file = "hunter_data.csv"
        self.quests_file = "quests_data.csv"
        self.init_files()

    def init_files(self):
        
        if not os.path.exists(self.hunter_file):
            df = pd.DataFrame([{
                "id": 1, 
                "name": "Player", 
                "total_xp": 0, 
                "streak": 0, 
                "last_login": str(date.today())
            }])
            df.to_csv(self.hunter_file, index=False)

        
        if not os.path.exists(self.quests_file):
            defaults = [
                {"id": 1, "title": "Make bed", "difficulty": "Easy", "xp_reward": 10, "category": "Home", "type": "GOOD", "completed": 0, "date_assigned": str(date.today())},
                {"id": 2, "title": "Workout", "difficulty": "Hard", "xp_reward": 50, "category": "Health", "type": "GOOD", "completed": 0, "date_assigned": str(date.today())},
                {"id": 3, "title": "Smoke / Vape", "difficulty": "Hard", "xp_reward": 20, "category": "Vice", "type": "BAD", "completed": 0, "date_assigned": str(date.today())}
            ]
            df = pd.DataFrame(defaults)
            df.to_csv(self.quests_file, index=False)

    def get_hunter(self):
        df = pd.read_csv(self.hunter_file)
        return tuple(df.iloc[0].values)

    def update_hunter(self, xp, streak, last_login):
        df = pd.read_csv(self.hunter_file)
        df.loc[0, ['total_xp', 'streak', 'last_login']] = [xp, streak, last_login]
        df.to_csv(self.hunter_file, index=False)

    def get_todays_quests(self):
        if not os.path.exists(self.quests_file): return []
        df = pd.read_csv(self.quests_file)
        today = str(date.today())
        today_df = df[df['date_assigned'] == today]
        return [tuple(x) for x in today_df.to_numpy()]

    def add_custom_quest(self, title, difficulty, xp, q_type):
        df = pd.read_csv(self.quests_file)
        new_id = int(df['id'].max() + 1) if not df.empty else 1
        category = "Vice" if "bad" in q_type.lower() else "General"
        
        new_row = {
            "id": new_id, "title": title, "difficulty": difficulty, 
            "xp_reward": xp, "category": category, "type": q_type, 
            "completed": 0, "date_assigned": str(date.today())
        }
        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
        df.to_csv(self.quests_file, index=False)

    def toggle_quest_status(self, quest_id, is_completed):
        df = pd.read_csv(self.quests_file)
        df.loc[df['id'] == quest_id, 'completed'] = 1 if is_completed else 0
        df.to_csv(self.quests_file, index=False)

    def delete_quest(self, quest_id):
        df = pd.read_csv(self.quests_file)
        df = df[df['id'] != quest_id]
        df.to_csv(self.quests_file, index=False)

    def reset_daily_quests(self):
        df = pd.read_csv(self.quests_file)
        df['completed'] = 0
        df['date_assigned'] = str(date.today())
        df.to_csv(self.quests_file, index=False)


class SystemLogic:
    def __init__(self, db):
        self.db = db
        self.refresh_data()
        self.check_daily_reset()

    def refresh_data(self):
        data = self.db.get_hunter()
        self.xp = int(data[2])
        self.streak = int(data[3])
        self.last_login = str(data[4])

    @property
    def level(self):
        return math.floor(self.xp / 100)

    @property
    def xp_progress(self):
        if self.xp < 0: return (0, 100)
        return (self.xp % 100, 100)

    def check_daily_reset(self):
        try:
            last_login_date = date.fromisoformat(self.last_login)
        except ValueError:
            last_login_date = date.today()

        if date.today() > last_login_date:
            if date.today() == last_login_date + timedelta(days=1):
                self.streak += 1
            else:
                self.streak = 0
            self.db.reset_daily_quests()
            self.update_save(str(date.today()))

    def modify_xp(self, amount):
        self.xp += amount
        self.update_save(str(date.today()))

    def update_save(self, login_date):
        self.db.update_hunter(self.xp, self.streak, login_date)


class CalendarStrip(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.pack(fill="x", padx=10, pady=(0, 20))
        
        today = datetime.now()
        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        start_of_week = today - timedelta(days=today.weekday())
        
        for i in range(7):
            current_day = start_of_week + timedelta(days=i)
            is_today = current_day.date() == today.date()
            
            day_frame = ctk.CTkFrame(
                self, width=45, height=65, 
                fg_color=COLORS["primary"] if is_today else COLORS["surface"],
                corner_radius=12
            )
            day_frame.pack(side="left", padx=4, expand=True)
            
            ctk.CTkLabel(day_frame, text=days[current_day.weekday()], font=("Arial", 10),
                         text_color="white" if is_today else COLORS["text_dim"]).place(relx=0.5, rely=0.3, anchor="center")
            
            ctk.CTkLabel(day_frame, text=str(current_day.day), font=("Arial", 16, "bold"),
                         text_color="white").place(relx=0.5, rely=0.7, anchor="center")

class ModernHabitCard(ctk.CTkFrame):
    def __init__(self, master, quest_id, title, difficulty, xp, category, q_type, is_done, on_toggle, on_delete):
        self.quest_id = quest_id
        self.xp = xp
        self.q_type = q_type 
        self.on_toggle = on_toggle
        self.on_delete = on_delete
        self.is_done = is_done
        
        is_bad = (q_type == "BAD")
        card_bg = COLORS["danger"] if is_bad else COLORS["success"]
        icon_bg = COLORS["danger_dark"] if is_bad else COLORS["success_dark"]
        icon_char = "⬇" if is_bad else "⬆"
        
        super().__init__(master, fg_color=card_bg, corner_radius=16)
        self.pack(fill="x", pady=6, padx=15)

        self.icon_frame = ctk.CTkFrame(self, width=40, height=40, fg_color=icon_bg, corner_radius=12)
        self.icon_frame.pack(side="left", padx=15, pady=15)
        ctk.CTkLabel(self.icon_frame, text=icon_char, font=("Arial", 22, "bold"), text_color="white").place(relx=0.5, rely=0.5, anchor="center")

        self.info_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.info_frame.pack(side="left", fill="both", expand=True)
        
        self.lbl_title = ctk.CTkLabel(self.info_frame, text=title, font=("Arial", 14, "bold"), 
                                      text_color=COLORS["text_main"], anchor="w")
        self.lbl_title.pack(fill="x", pady=(10, 0))
        
        sign = "-" if is_bad else "+"
        self.lbl_sub = ctk.CTkLabel(self.info_frame, text=f"{difficulty} • {category} • {sign}{xp} XP", 
                                    font=("Arial", 11), text_color=COLORS["text_main"], anchor="w")
        self.lbl_sub.pack(fill="x")

        self.btn_check = ctk.CTkButton(
            self, text="✔" if is_done else "", width=30, height=30, corner_radius=15,
            fg_color=COLORS["text_main"] if is_done else icon_bg,
            text_color=card_bg if is_done else COLORS["text_main"],
            command=self.toggle_action
        )
        self.btn_check.pack(side="right", padx=(5, 15))

        self.btn_delete = ctk.CTkButton(
            self, text="✕", width=30, height=30, corner_radius=15,
            fg_color="transparent", text_color=COLORS["text_main"],
            hover_color=icon_bg, command=self.delete_action
        )
        self.btn_delete.pack(side="right", padx=0) 

    def toggle_action(self):
        self.is_done = not self.is_done
        self.on_toggle(self.quest_id, self.xp, self.q_type, self.is_done)

    def delete_action(self):
        if messagebox.askyesno("Delete", "Remove this habit permanently?"):
            self.on_delete(self.quest_id)


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Habit Tracker (Pandas/CSV Edition)")
        self.geometry("400x800")
        self.configure(fg_color=COLORS["bg"])
        self.resizable(False, False)

        self.db = CSVEngine()
        self.logic = SystemLogic(self.db)
        
        self.draw_header()
        self.calendar_strip = CalendarStrip(self)
        
        self.scroll_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll_frame.pack(fill="both", expand=True, pady=(10, 0))
        
        self.draw_footer()
        self.load_quests()

    def draw_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        ctk.CTkLabel(header, text="Today", font=("Arial", 28, "bold"), text_color="white").pack(side="left", anchor="n")
        
        stats_frame = ctk.CTkFrame(header, fg_color="transparent")
        stats_frame.pack(side="right", fill="y")
        
        self.lbl_lvl = ctk.CTkLabel(stats_frame, text="Lvl 0", font=("Arial", 20, "bold"), text_color=COLORS["secondary"])
        self.lbl_lvl.pack(anchor="e")
        
        self.xp_bar = ctk.CTkProgressBar(stats_frame, width=120, height=8, progress_color=COLORS["bar_fill"], fg_color=COLORS["bar_bg"])
        self.xp_bar.pack(pady=5, anchor="e")

        self.lbl_progress = ctk.CTkLabel(stats_frame, text="0 / 100 XP", font=("Arial", 10), text_color=COLORS["text_dim"])
        self.lbl_progress.pack(anchor="e")

        self.lbl_total = ctk.CTkLabel(stats_frame, text="Total: 0", font=("Arial", 9), text_color=COLORS["secondary"])
        self.lbl_total.pack(anchor="e")
        
        self.update_header_stats()

    def update_header_stats(self):
        lvl = self.logic.level
        curr_xp, max_xp = self.logic.xp_progress
        total = self.logic.xp

        self.lbl_lvl.configure(text=f"Lvl {lvl}")
        self.lbl_progress.configure(text=f"{curr_xp} / {max_xp} XP")
        self.lbl_total.configure(text=f"Lifetime XP: {total}")
        self.xp_bar.set(curr_xp / max_xp)

    def draw_footer(self):
        self.footer = ctk.CTkFrame(self, height=90, fg_color=COLORS["bg"], corner_radius=0)
        self.footer.pack(fill="x", side="bottom")
        
        self.fab = ctk.CTkButton(
            self.footer, text="+", font=("Arial", 30), width=60, height=60, corner_radius=30,
            fg_color=COLORS["primary"], hover_color="#C2185B", command=self.show_add_dialog
        )
        self.fab.place(relx=0.85, rely=0.5, anchor="center")

    def show_add_dialog(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Add Habit")
        dialog.geometry("300x350")
        dialog.attributes("-topmost", True)
        
        ctk.CTkLabel(dialog, text="Habit Name:", font=("Arial", 14)).pack(pady=(20, 5))
        entry = ctk.CTkEntry(dialog)
        entry.pack(pady=5)
        
        type_var = ctk.StringVar(value="Good Habit")
        seg_type = ctk.CTkSegmentedButton(dialog, values=["Good Habit", "Bad Habit"], variable=type_var)
        seg_type.pack(pady=15)

        intensity_var = ctk.StringVar(value="Medium")
        seg_intensity = ctk.CTkSegmentedButton(dialog, values=["Easy", "Medium", "Hard"], variable=intensity_var)
        seg_intensity.pack(pady=5)
        
        def save():
            name = entry.get()
            if not name: return
            q_type = "BAD" if type_var.get() == "Bad Habit" else "GOOD"
            difficulty = intensity_var.get()
            xp = {"Easy": 10, "Medium": 20, "Hard": 50}.get(difficulty, 20)
            
            self.db.add_custom_quest(name, difficulty, xp, q_type)
            self.load_quests()
            dialog.destroy()
            
        ctk.CTkButton(dialog, text="Create", fg_color=COLORS["primary"], command=save).pack(pady=20)

    def load_quests(self):
        for widget in self.scroll_frame.winfo_children(): widget.destroy()
        quests = self.db.get_todays_quests()
        if not quests:
            ctk.CTkLabel(self.scroll_frame, text="No habits for today", text_color="gray").pack(pady=20)
        for q in quests:
            ModernHabitCard(
                self.scroll_frame, 
                quest_id=q[0], title=q[1], difficulty=q[2], xp=q[3], category=q[4], 
                q_type=q[5], is_done=bool(q[6]), 
                on_toggle=self.handle_toggle, on_delete=self.handle_delete
            )

    def handle_toggle(self, quest_id, xp, q_type, is_done):
        multiplier = 1 if q_type == "GOOD" else -1
        self.logic.modify_xp((xp * multiplier) if is_done else -(xp * multiplier))
        self.db.toggle_quest_status(quest_id, is_done)
        self.logic.refresh_data()
        self.update_header_stats()
        self.load_quests() 
        
    def handle_delete(self, quest_id):
        self.db.delete_quest(quest_id)
        self.load_quests()

if __name__ == "__main__":
    app = App()
    app.mainloop()