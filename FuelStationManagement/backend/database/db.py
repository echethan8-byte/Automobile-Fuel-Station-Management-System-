
import sqlite3
from pathlib import Path

# Find the main project folder
BASE_DIR = Path(__file__).resolve().parents[2]

# Database file location
DATABASE_PATH = BASE_DIR / "fuel_station.db"


def get_connection():
    """Create and return a database connection."""

    connection = sqlite3.connect(DATABASE_PATH)

    # Enable foreign key checking
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database():
    """Create all database tables."""

    schema_path = Path(__file__).with_name("schema.sql")

    with get_connection() as connection:
        schema = schema_path.read_text(encoding="utf-8")
        connection.executescript(schema)

    print("Database initialized successfully!")


if __name__ == "__main__":
    initialize_database()
