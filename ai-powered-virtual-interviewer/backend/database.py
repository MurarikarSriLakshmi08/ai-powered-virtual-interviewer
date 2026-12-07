import os
import sqlite3
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

DB_PATH = os.getenv("DATABASE_PATH", "interviews.db")


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True) if Path(DB_PATH).parent != Path(".") else None
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS interview_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL,
                interview_type TEXT NOT NULL,
                questions TEXT NOT NULL,
                answers TEXT NOT NULL,
                evaluation TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        connection.commit()


def save_interview(role, interview_type, questions, answers, evaluation):
    with get_connection() as connection:
        cursor = connection.execute(
            """INSERT INTO interview_sessions
               (role, interview_type, questions, answers, evaluation)
               VALUES (?, ?, ?, ?, ?)""",
            (role, interview_type, questions, answers, evaluation),
        )
        connection.commit()
        return cursor.lastrowid


def get_recent_interviews(limit=10):
    with get_connection() as connection:
        return connection.execute(
            """SELECT id, role, interview_type, created_at
               FROM interview_sessions ORDER BY id DESC LIMIT ?""",
            (limit,),
        ).fetchall()
