import sqlite3
import shutil
import os
from typing import List
from database.models import Persona

class DBManager:
    """Handles SQLite operations and Export/Import functionality."""
    
    def __init__(self, db_path: str = "data/persona_scroller.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.init_db()

    def _connect(self):
        """Creates and returns a database connection with foreign keys enabled."""
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def init_db(self):
        """Initializes tables based on the required schema."""
        with self._connect() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS personas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT,
                    platform_credentials TEXT,
                    static_description TEXT,
                    current_memory TEXT,
                    keyword_file_path TEXT,
                    target_platforms TEXT,
                    advanced_settings TEXT,
                    is_active INTEGER DEFAULT 0
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    persona_id INTEGER,
                    platform_target TEXT,
                    start_time TEXT,
                    end_time TEXT,
                    diary_entry TEXT,
                    algorithm_drift_score REAL,
                    FOREIGN KEY(persona_id) REFERENCES personas(id) ON DELETE CASCADE
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS video_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER,
                    video_url TEXT,
                    creator_id TEXT,
                    classification TEXT,
                    transcript TEXT,
                    dwell_time REAL,
                    total_duration REAL,
                    initial_interest_score REAL,
                    FOREIGN KEY(session_id) REFERENCES sessions(id) ON DELETE CASCADE
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS prism_surveys (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER,
                    creator_id TEXT,
                    survey_type TEXT,
                    scores_json TEXT,
                    final_parasocial_score REAL,
                    FOREIGN KEY(session_id) REFERENCES sessions(id) ON DELETE CASCADE
                )
            ''')
            conn.commit()

    def add_persona(self, persona: Persona) -> int:
        """Inserts a new persona into the database."""
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO personas (name, platform_credentials, static_description, current_memory, keyword_file_path, target_platforms, advanced_settings, is_active)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (persona.name, persona.platform_credentials, persona.static_description, persona.current_memory, 
                  persona.keyword_file_path, persona.target_platforms, persona.advanced_settings, int(persona.is_active)))
            conn.commit()
            return cursor.lastrowid

    def update_persona(self, persona: Persona):
        """Updates an existing persona's data."""
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE personas 
                SET name=?, platform_credentials=?, static_description=?, current_memory=?, keyword_file_path=?, target_platforms=?, advanced_settings=?, is_active=?
                WHERE id=?
            ''', (persona.name, persona.platform_credentials, persona.static_description, persona.current_memory, 
                  persona.keyword_file_path, persona.target_platforms, persona.advanced_settings, int(persona.is_active), persona.id))
            conn.commit()

    def update_persona_status(self, persona_id: int, is_active: bool):
        """Toggles the active state for orchestration."""
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE personas SET is_active = ? WHERE id = ?", (int(is_active), persona_id))
            conn.commit()

    def delete_persona(self, persona_id: int):
        """Deletes a persona entirely (cascades to delete related logs/sessions)."""
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM personas WHERE id = ?", (persona_id,))
            conn.commit()

    def get_all_personas(self) -> List[Persona]:
        """Retrieves all personas from the database."""
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM personas")
            rows = cursor.fetchall()
            return [Persona(id=r[0], name=r[1], platform_credentials=r[2], static_description=r[3], 
                            current_memory=r[4], keyword_file_path=r[5], target_platforms=r[6], 
                            advanced_settings=r[7], is_active=bool(r[8])) for r in rows]

    def export_db(self, destination_path: str):
        shutil.copy2(self.db_path, destination_path)

    def import_db(self, source_path: str):
        if os.path.exists(source_path):
            shutil.copy2(source_path, self.db_path)