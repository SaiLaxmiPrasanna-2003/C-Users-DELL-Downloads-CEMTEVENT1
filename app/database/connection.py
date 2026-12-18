import sqlite3
from pathlib import Path

def get_db_connection():
    conn = sqlite3.connect(str(Path(__file__).resolve().parents[2] / 'college.db'))
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            mobile TEXT NOT NULL,
            gender TEXT NOT NULL,
            department TEXT NOT NULL
        )
    """)
# CREATE FACULTY TABLE
    conn.execute("""
        CREATE TABLE IF NOT EXISTS faculty (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            faculty_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            mobile TEXT NOT NULL,
            gender TEXT NOT NULL,
            department TEXT NOT NULL,
            designation TEXT NOT NULL
        )
    """)

    # CREATE COURSES TABLE
    conn.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_id TEXT UNIQUE NOT NULL,
            course_name TEXT NOT NULL,
            department TEXT NOT NULL,
            duration TEXT NOT NULL,
            fees TEXT NOT NULL,
            description TEXT
        )
    """)

    # CREATE / UPDATE EVENT REGISTRATIONS TABLE
    conn.execute("""
        CREATE TABLE IF NOT EXISTS event_registrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            registration_code TEXT UNIQUE,
            event_name TEXT NOT NULL,
            participant_type TEXT NOT NULL DEFAULT 'Junior',
            participant_name TEXT NOT NULL,
            participant_id TEXT NOT NULL,
            student_name TEXT,
            student_id TEXT,
            email TEXT NOT NULL,
            mobile TEXT NOT NULL,
            gender TEXT NOT NULL,
            department TEXT NOT NULL,
            designation TEXT,
            event_details TEXT NOT NULL,
            participant_count INTEGER NOT NULL DEFAULT 1,
            event_date TEXT
        )
    """)

    # Migrate databases created by the earlier version of this project.
    columns = [row["name"] for row in
               conn.execute("PRAGMA table_info(event_registrations)")]

    migrations = {
        "registration_code": "ALTER TABLE event_registrations ADD COLUMN registration_code TEXT",
        "participant_name": "ALTER TABLE event_registrations ADD COLUMN participant_name TEXT",
        "participant_id": "ALTER TABLE event_registrations ADD COLUMN participant_id TEXT",
        "designation": "ALTER TABLE event_registrations ADD COLUMN designation TEXT",
        "student_name": "ALTER TABLE event_registrations ADD COLUMN student_name TEXT",
        "student_id": "ALTER TABLE event_registrations ADD COLUMN student_id TEXT",
    }
    for column, sql in migrations.items():
        if column not in columns:
            conn.execute(sql)

    # Copy old student fields into the new common participant fields.
    columns = [row["name"] for row in
               conn.execute("PRAGMA table_info(event_registrations)")]
    if "student_name" in columns:
        conn.execute("""
            UPDATE event_registrations
            SET participant_name = COALESCE(participant_name, student_name)
            WHERE participant_name IS NULL
        """)
    if "student_id" in columns:
        conn.execute("""
            UPDATE event_registrations
            SET participant_id = COALESCE(participant_id, student_id)
            WHERE participant_id IS NULL
        """)



    conn.commit()
    conn.close()

