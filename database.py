import sqlite3
import json
from datetime import datetime

class DatabaseManager:
    def __init__(self, db_name='app_data.db'):
        self.conn = sqlite3.connect(db_name, check_same_thread=False)
        self.cursor = self.conn.cursor()
        self.create_tables()

    def create_tables(self):
        # Tasks Table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                category TEXT,
                is_completed INTEGER DEFAULT 0,
                created_at TEXT
            )
        ''')
        
        # Habits Table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS habits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                type TEXT, -- "daily" or "weekly"
                streak INTEGER DEFAULT 0,
                last_completed_date TEXT
            )
        ''')

        # Goals Table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS goals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                current_progress REAL DEFAULT 0,
                max_progress REAL DEFAULT 100,
                unit TEXT DEFAULT '%'
            )
        ''')

        # Notes Table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT,
                content TEXT,
                created_at TEXT
            )
        ''')
        
        # Settings Table for persistence (theme, etc.)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        ''')
        
        self.conn.commit()

    # --- TASKS ---
    def add_task(self, title, category="Personal"):
        self.cursor.execute("INSERT INTO tasks (title, category, created_at) VALUES (?, ?, ?)",
                            (title, category, datetime.now().strftime("%Y-%m-%d")))
        self.conn.commit()
        return self.cursor.lastrowid

    def get_tasks(self, pending_only=False):
        if pending_only:
            self.cursor.execute("SELECT * FROM tasks WHERE is_completed = 0")
        else:
            self.cursor.execute("SELECT * FROM tasks")
        return self.cursor.fetchall()

    def toggle_task(self, task_id, status):
        self.cursor.execute("UPDATE tasks SET is_completed = ? WHERE id = ?", (1 if status else 0, task_id))
        self.conn.commit()

    def delete_task(self, task_id):
        self.cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        self.conn.commit()

    # --- HABITS ---
    def add_habit(self, title, freq="daily"):
        self.cursor.execute("INSERT INTO habits (title, type) VALUES (?, ?)", (title, freq))
        self.conn.commit()

    def get_habits(self):
        self.cursor.execute("SELECT * FROM habits")
        return self.cursor.fetchall()

    def update_habit_streak(self, habit_id, new_streak, last_date):
        self.cursor.execute("UPDATE habits SET streak = ?, last_completed_date = ? WHERE id = ?", 
                            (new_streak, last_date, habit_id))
        self.conn.commit()
    
    def delete_habit(self, habit_id):
        self.cursor.execute("DELETE FROM habits WHERE id = ?", (habit_id,))
        self.conn.commit()

    # --- GOALS ---
    def add_goal(self, title, max_prog=100, unit="%"):
        self.cursor.execute("INSERT INTO goals (title, current_progress, max_progress, unit) VALUES (?, ?, ?, ?)",
                            (title, 0, max_prog, unit))
        self.conn.commit()

    def get_goals(self):
        self.cursor.execute("SELECT * FROM goals")
        return self.cursor.fetchall()

    def update_goal(self, goal_id, progress):
        self.cursor.execute("UPDATE goals SET current_progress = ? WHERE id = ?", (progress, goal_id))
        self.conn.commit()
    
    def delete_goal(self, goal_id):
        self.cursor.execute("DELETE FROM goals WHERE id = ?", (goal_id,))
        self.conn.commit()

    # --- NOTES ---
    def add_note(self, title, content):
        self.cursor.execute("INSERT INTO notes (title, content, created_at) VALUES (?, ?, ?)",
                            (title, content, datetime.now().strftime("%Y-%m-%d %H:%M")))
        self.conn.commit()

    def get_notes(self):
        self.cursor.execute("SELECT * FROM notes ORDER BY id DESC")
        return self.cursor.fetchall()

    def update_note(self, note_id, title, content):
        self.cursor.execute("UPDATE notes SET title = ?, content = ? WHERE id = ?", (title, content, note_id))
        self.conn.commit()

    def delete_note(self, note_id):
        self.cursor.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        self.conn.commit()

    # --- SETTINGS ---
    def get_setting(self, key, default=None):
        self.cursor.execute("SELECT value FROM settings WHERE key = ?", (key,))
        res = self.cursor.fetchone()
        return res[0] if res else default

    def set_setting(self, key, value):
        self.cursor.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, str(value)))
        self.conn.commit()

    def close(self):
        self.conn.close()
