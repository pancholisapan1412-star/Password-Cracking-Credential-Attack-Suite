
import sqlite3
import os

# Database location
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE_PATH = os.path.join(BASE_DIR, "analysis_history.db")


def initialize_db():
    """Create the analysis history table if it doesn't exist."""

    connection = sqlite3.connect(DATABASE_PATH)

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS analysis_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                analysis_type TEXT NOT NULL,
                result_label TEXT NOT NULL,
                summary TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        connection.commit()
    finally:
        connection.close()


def save_analysis(analysis_type, result_label, summary):
    """Save non-sensitive analysis metadata."""

    initialize_db()

    connection = sqlite3.connect(DATABASE_PATH)

    try:
        connection.execute("""
            INSERT INTO analysis_history
            (analysis_type, result_label, summary)
            VALUES (?, ?, ?)
        """, (analysis_type, result_label, summary))

        connection.commit()
    finally:
        connection.close()


def get_history():
    """Retrieve previous analysis records."""

    initialize_db()

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    try:
        records = connection.execute("""
            SELECT id, analysis_type, result_label, summary, created_at
            FROM analysis_history
            ORDER BY id DESC
        """).fetchall()

        return [dict(record) for record in records]
    finally:
        connection.close()


def get_dashboard_stats():
    """Calculate dashboard statistics."""

    initialize_db()

    connection = sqlite3.connect(DATABASE_PATH)

    try:
        total_passwords = connection.execute("""
            SELECT COUNT(*)
            FROM analysis_history
            WHERE analysis_type = 'Password'
        """).fetchone()[0]

        weak_passwords = connection.execute("""
            SELECT COUNT(*)
            FROM analysis_history
            WHERE analysis_type = 'Password'
            AND LOWER(result_label) LIKE '%weak%'
        """).fetchone()[0]

        total_analyses = connection.execute("""
            SELECT COUNT(*)
            FROM analysis_history
        """).fetchone()[0]

        return {
            "total_passwords": total_passwords,
            "weak_passwords": weak_passwords,
            "total_analyses": total_analyses
        }
    finally:
        connection.close()


# Automatically initialize database when this module loads
initialize_db()


if __name__ == "__main__":

    print("Database initialized successfully!")

    print("\nDashboard Statistics:")
    print(get_dashboard_stats())

    print("\nDatabase History:")

    for record in get_history():
        print(record)
