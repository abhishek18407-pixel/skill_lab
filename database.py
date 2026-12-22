import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "hostel_complaints.db"


def get_connection():
    """Establish and return a SQLite connection with foreign key support enabled."""
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn
    except sqlite3.Error as e:
        print(f"Database connection error: {e}")
        raise


def init_db():
    """Create the database and required tables if they do not exist."""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                student_id INTEGER PRIMARY KEY AUTOINCREMENT,
                usn TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                room_number TEXT NOT NULL,
                contact TEXT NOT NULL
            );
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS complaints (
                complaint_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                complaint_date TEXT NOT NULL,
                status TEXT DEFAULT 'Pending',
                resolution_note TEXT,
                FOREIGN KEY (student_id) REFERENCES students(student_id)
            );
            """
        )

        conn.commit()
        print(f"Database initialized successfully at: {DB_PATH}")
    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        print(f"Error initializing database: {e}")
        raise
    finally:
        if conn:
            conn.close()


if __name__ == "__main__":
    init_db()
