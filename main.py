import os
import plyer
from kivy.lang import Builder
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.properties import StringProperty, NumericProperty, BooleanProperty, ObjectProperty
from kivymd.app import MDApp
from kivymd.uix.dialog import MDDialog
from kivymd.uix.button import MDFlatButton, MDFillRoundFlatButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.list import TwoLineAvatarIconListItem, ILeftBodyTouch, IRightBodyTouch, OneLineAvatarIconListItem
from kivymd.uix.selectioncontrol import MDCheckbox, MDSwitch
from kivymd.uix.pickers import MDDatePicker
from datetime import datetime, timedelta

from database import DatabaseManager

# --- Custom List Items ---

class RightCheckbox(IRightBodyTouch, MDCheckbox):
    '''Custom checkbox for task list'''
    pass

class RightSwitch(IRightBodyTouch, MDSwitch):
    '''Custom switch for settings'''
    pass

class TaskItem(TwoLineAvatarIconListItem):
    '''Custom list item for tasks'''
    icon_name = StringProperty("checkbox-blank-circle-outline")
    is_done = BooleanProperty(False)
    task_id = NumericProperty(0)

    def on_check(self, active):
        self.is_done = active
        self.icon_name = "checkbox-marked-circle-outline" if active else "checkbox-blank-circle-outline"
        # Notify app to update DB
        app = MDApp.get_running_app()
        app.update_task_status(self.task_id, active)

    def on_click(self):
        # Optional: Open details or edit
        pass

class HabitItem(TwoLineAvatarIconListItem):
    '''Custom list item for habits'''
    habit_id = NumericProperty(0)
    streak_color = StringProperty("Gray")

    def on_done(self):
        app = MDApp.get_running_app()
        app.check_habit(self.habit_id)

class GoalItem(MDBoxLayout):
    '''Custom card for goals'''
    title = StringProperty("")
    current = NumericProperty(0)
    target = NumericProperty(100)
    unit = StringProperty("%")
    goal_id = NumericProperty(0)
    progress_percent = NumericProperty(0)

    def on_edit(self):
        app = MDApp.get_running_app()
        app.show_update_goal_dialog(self.goal_id, self.current, self.target, self.title)

# --- Screens ---

class SplashScreen(Screen):
    def on_enter(self, *args):
        # Wait 2 seconds then switch to home
        Clock.schedule_once(self.switch_to_home, 2.5)

    def switch_to_home(self, dt):
        self.manager.current = "home"

class HomeScreen(Screen):
    pass

class TasksScreen(Screen):
    def on_enter(self):
        MDApp.get_running_app().refresh_tasks()

class HabitsScreen(Screen):
    def on_enter(self):
        MDApp.get_running_app().refresh_habits()

class GoalsScreen(Screen):
    def on_enter(self):
        MDApp.get_running_app().refresh_goals()

class NotesScreen(Screen):
    def on_enter(self):
        MDApp.get_running_app().refresh_notes()

class NoteEditorScreen(Screen):
    def on_enter(self):
        # Clear fields or load existing note if editing (logic handled in App)
        pass
    
    def save_note(self):
        title = self.ids.note_title.text
        content = self.ids.note_content.text
        MDApp.get_running_app().save_current_note(title, content)

class PomodoroScreen(Screen):
    timer_seconds = NumericProperty(25 * 60)
    is_running = BooleanProperty(False)
    timer_event = None
    
    def start_timer(self):
        if not self.is_running:
            self.is_running = True
            self.ids.status_label.text = "Focus Mode On!"
            self.timer_event = Clock.schedule_interval(self.update_time, 1)

    def pause_timer(self):
        if self.is_running:
            self.is_running = False
            self.ids.status_label.text = "Paused"
            if self.timer_event:
                self.timer_event.cancel()

    def reset_timer(self):
        self.pause_timer()
        self.timer_seconds = 25 * 60
        self.ids.timer_label.text = "25:00"
        self.ids.status_label.text = "Ready to focus?"

    def update_time(self, dt):
        if self.timer_seconds > 0:
            self.timer_seconds -= 1
            minutes = self.timer_seconds // 60
            seconds = self.timer_seconds % 60
            self.ids.timer_label.text = f"{minutes:02}:{seconds:02}"
        else:
            self.pause_timer()
            self.ids.status_label.text = "Good job! 🙂"
            self.ids.timer_label.text = "00:00"
            try:
                plyer.notification.notify(title="Pomodoro", message="Session Complete! Good job! 🙂")
            except:
                pass

class HelpScreen(Screen):
    pass

class SettingsScreen(Screen):
    pass


# --- Main Application ---

class CompanionApp(MDApp):
    db = None
    current_note_id = None
    dialog = None

    def build(self):
        self.title = "Study Companion"
        self.theme_cls.primary_palette = "Pink"  # Friendly default
        self.theme_cls.theme_style = "Light"
        
        # Determine absolute path to KV
        # This helps if running from different dirs
        kv_path = os.path.join(os.path.dirname(__file__), 'kv', 'main.kv')
        return Builder.load_file(kv_path)

    def on_start(self):
        # Initialize Database
        db_path = os.path.join(os.path.dirname(__file__), 'app_data.db')
        self.db = DatabaseManager(db_path)
        
        # Load Theme Settings
        saved_theme = self.db.get_setting("theme_style", "Light")
        self.theme_cls.theme_style = saved_theme
        
        saved_palette = self.db.get_setting("primary_palette", "Pink")
        self.theme_cls.primary_palette = saved_palette

    def on_stop(self):
        if self.db:
            self.db.close()

    # --- Navigation ---
    def switch_screen(self, screen_name):
        self.root.current = screen_name

    # --- Theme Logic ---
    def toggle_theme(self, active):
        self.theme_cls.theme_style = "Dark" if active else "Light"
        self.db.set_setting("theme_style", self.theme_cls.theme_style)

    def cycle_primary_palette(self):
        colors = ["Pink", "Purple", "Teal", "Cyan", "LightBlue", "Green", "Amber", "Orange"]
        try:
            current_idx = colors.index(self.theme_cls.primary_palette)
            next_idx = (current_idx + 1) % len(colors)
        except ValueError:
            next_idx = 0
        
        self.theme_cls.primary_palette = colors[next_idx]
        self.db.set_setting("primary_palette", self.theme_cls.primary_palette)

    # --- Tasks Logic ---
    def refresh_tasks(self):
        tasks_screen = self.root.get_screen("tasks")
        tasks_screen.ids.task_list.clear_widgets()
        
        tasks = self.db.get_tasks()
        # Sort: Pending first, then Completed
        tasks = sorted(tasks, key=lambda x: x[3]) # x[3] is is_completed
        
        for t in tasks:
            # t: id, title, category, is_completed, created_at
            item = TaskItem(
                text=t[1],
                secondary_text=t[2] if t[2] else "",
                is_done=bool(t[3]),
                task_id=t[0],
                icon_name="checkbox-marked-circle-outline" if t[3] else "checkbox-blank-circle-outline"
            )
            tasks_screen.ids.task_list.add_widget(item)

    def update_task_status(self, task_id, is_completed):
        self.db.toggle_task(task_id, is_completed)
        # Subtle animation or sound could go here
        # For now, just refresh list to re-sort or just keep as is
        # Maybe refresh after a delay so it doesn't jump immediately
        Clock.schedule_once(lambda dt: self.refresh_tasks(), 0.5)

    def show_add_task_dialog(self):
        if not self.dialog:
            self.dialog = MDDialog(
                title="New Task",
                type="custom",
                content_cls=MDBoxLayout(
                    MDTextField(id="new_task_field", hint_text="Task Name"),
                    orientation="vertical",
                    size_hint_y=None,
                    height="50dp"
                ),
                buttons=[
                    MDFlatButton(text="CANCEL", on_release=self.close_dialog),
                    MDFillRoundFlatButton(text="ADD", on_release=self.add_task_from_dialog)
                ],
            )
        self.dialog.open()

    def add_task_from_dialog(self, *args):
        # Access the text field. The content_cls is the boxlayout
        content = self.dialog.content_cls
        text_field = content.children[0] # Assuming only one child
        # Kivy lists children in reverse order of addition usually, but let's check id if possible
        # Or just iterate to find MDTextField
        for child in content.children:
            if isinstance(child, MDTextField):
                 text_field = child
                 break
        
        task_title = text_field.text
        if task_title.strip():
            self.db.add_task(task_title)
            text_field.text = ""
            self.refresh_tasks()
        self.close_dialog()

    # --- Habits Logic ---
    def refresh_habits(self):
        screen = self.root.get_screen("habits")
        screen.ids.habit_list.clear_widgets()
        
        habits = self.db.get_habits()
        today_str = datetime.now().strftime("%Y-%m-%d")
        
        for h in habits:
            # h: id, title, type, streak, last_completed_date
            habit_id, title, htype, streak, last_date = h
            
            is_done_today = (last_date == today_str)
            streak_color = "Orange" if is_done_today else "Gray"
            
            item = HabitItem(
                text=title,
                secondary_text=f"Streak: {streak} | {htype}",
                habit_id=habit_id,
                streak_color=streak_color
            )
            screen.ids.habit_list.add_widget(item)

    def check_habit(self, habit_id):
        # Get current habit data
        # Normally would need a DB fetch or pass data. Simulating fetch:
        habits = self.db.get_habits()
        habit = next((h for h in habits if h[0] == habit_id), None)
        if not habit: return
        
        _, _, _, streak, last_date = habit
        today = datetime.now()
        today_str = today.strftime("%Y-%m-%d")
        
        if last_date == today_str:
            # Already done today
            return
        
        last_dt = datetime.strptime(last_date, "%Y-%m-%d") if last_date else None
        
        # Basic streak logic: if last was yesterday, streak + 1, else reset (unless it's new)
        new_streak = streak + 1
        if last_dt:
            delta = today - last_dt
            if delta.days > 1:
                new_streak = 1 # Reset if missed a day
        
        self.db.update_habit_streak(habit_id, new_streak, today_str)
        self.refresh_habits()

    def show_add_habit_dialog(self):
        # Similar to task dialog but simple for now
        # Re-using dialog logic for simplicity or create new one
        self.habit_dialog = MDDialog(
            title="New Habit",
            type="custom",
            content_cls=MDBoxLayout(
                MDTextField(id="habit_field", hint_text="Habit Name"),
                orientation="vertical",
                size_hint_y=None,
                height="50dp"
            ),
            buttons=[
                MDFlatButton(text="CANCEL", on_release=lambda x: self.habit_dialog.dismiss()),
                MDFillRoundFlatButton(text="ADD", on_release=self.add_habit_from_dialog)
            ],
        )
        self.habit_dialog.open()

    def add_habit_from_dialog(self, *args):
        # find field
        content = self.habit_dialog.content_cls
        text_field = None
        for child in content.children:
            if isinstance(child, MDTextField):
                text_field = child
        
        if text_field and text_field.text.strip():
            self.db.add_habit(text_field.text.strip())
            self.refresh_habits()
        self.habit_dialog.dismiss()

    # --- Goals Logic ---
    def refresh_goals(self):
        screen = self.root.get_screen("goals")
        screen.ids.goal_list.clear_widgets()
        
        goals = self.db.get_goals()
        for g in goals:
            # id, title, cur, max, unit
            gid, title, cur, max_p, unit = g
            percent = (cur / max_p) * 100 if max_p > 0 else 0
            
            item = GoalItem(
                goal_id=gid,
                title=title,
                current=cur,
                target=max_p,
                unit=unit,
                progress_percent=percent
            )
            screen.ids.goal_list.add_widget(item)

    def show_add_goal_dialog(self):
        # Need multiple fields: Title, Target, Unit
        box = MDBoxLayout(orientation="vertical", size_hint_y=None, height="150dp", spacing="10dp")
        t_field = MDTextField(hint_text="Goal Title")
        target_field = MDTextField(hint_text="Target (number)", input_filter="float")
        unit_field = MDTextField(hint_text="Unit (e.g. pages, kg, %)")
        box.add_widget(t_field)
        box.add_widget(target_field)
        box.add_widget(unit_field)

        self.goal_dialog = MDDialog(
            title="New Goal",
            type="custom",
            content_cls=box,
            buttons=[
                MDFlatButton(text="CANCEL", on_release=lambda x: self.goal_dialog.dismiss()),
                MDFillRoundFlatButton(text="ADD", on_release=lambda x: self.add_goal_from_dialog(t_field, target_field, unit_field))
            ],
        )
        self.goal_dialog.open()

    def add_goal_from_dialog(self, t, targ, u):
        if t.text and targ.text:
            try:
                target_val = float(targ.text)
                self.db.add_goal(t.text, target_val, u.text or "")
                self.refresh_goals()
            except ValueError:
                pass
        self.goal_dialog.dismiss()

    def show_update_goal_dialog(self, gid, current, target, title):
        # Update progress
        box = MDBoxLayout(orientation="vertical", size_hint_y=None, height="80dp")
        p_field = MDTextField(hint_text="New Current Value", text=str(current), input_filter="float")
        box.add_widget(p_field)
        
        self.update_goal_dialog = MDDialog(
            title=f"Update {title}",
            type="custom",
            content_cls=box,
            buttons=[
                MDFlatButton(text="CANCEL", on_release=lambda x: self.update_goal_dialog.dismiss()),
                MDFillRoundFlatButton(text="UPDATE", on_release=lambda x: self.update_goal_val(gid, p_field))
            ],
        )
        self.update_goal_dialog.open()
        
    def update_goal_val(self, gid, field):
        try:
            val = float(field.text)
            self.db.update_goal(gid, val)
            self.refresh_goals()
        except:
            pass
        self.update_goal_dialog.dismiss()

    # --- Notes Logic ---
    def refresh_notes(self):
        screen = self.root.get_screen("notes")
        screen.ids.note_list.clear_widgets()
        
        notes = self.db.get_notes()
        for n in notes:
            # id, title, content, date
            nid, title, content, date = n
            # Show summary in list
            preview = content[:30] + "..." if len(content) > 30 else content
            
            item = TwoLineAvatarIconListItem(
                text=title if title else "Untitled Note",
                secondary_text=f"{date} | {preview}",
                on_release=lambda x, nid=nid, t=title, c=content: self.open_note_editor(nid, t, c)
            )
            item.add_widget(ILeftBodyTouch(icon="sticker-text-outline"))
            screen.ids.note_list.add_widget(item)

    def open_note_editor(self, note_id=None, title="", content=""):
        self.current_note_id = note_id
        
        editor = self.root.get_screen("note_editor")
        editor.ids.note_title.text = title or ""
        editor.ids.note_content.text = content or ""
        
        self.switch_screen("note_editor")

    def save_current_note(self, title, content):
        if self.current_note_id:
            self.db.update_note(self.current_note_id, title, content)
        else:
            if title or content:
                self.db.add_note(title, content)
        
        self.refresh_notes()
        self.switch_screen("notes")
    
    def show_search_note_dialog(self):
        # Placeholder for search
        pass

    def close_dialog(self, *args):
        if self.dialog:
            self.dialog.dismiss()

if __name__ == "__main__":
    CompanionApp().run()
