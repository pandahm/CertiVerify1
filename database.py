import os
import sqlite3

DATABASE_PATH = os.environ.get(
    "DATABASE_PATH",
    "instance/certiverify.db"
)


def get_connection():
    folder = os.path.dirname(DATABASE_PATH)

    if folder:
        os.makedirs(folder, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS certificates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                certificate_id TEXT UNIQUE NOT NULL,
                student_name TEXT NOT NULL,
                course TEXT NOT NULL,
                department TEXT,
                description TEXT,
                issue_date TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def add_certificate(
    certificate_id,
    student_name,
    course,
    department,
    description,
    issue_date
):
    with get_connection() as connection:
        connection.execute("""
            INSERT INTO certificates (
                certificate_id, student_name, course,
                department, description, issue_date
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            certificate_id, student_name, course,
            department, description, issue_date
        ))


def get_all_certificates():
    with get_connection() as connection:
        return connection.execute("""
            SELECT * FROM certificates ORDER BY id DESC
        """).fetchall()


def get_certificate(certificate_id):
    with get_connection() as connection:
        return connection.execute("""
            SELECT * FROM certificates
            WHERE certificate_id = ?
        """, (certificate_id,)).fetchone()