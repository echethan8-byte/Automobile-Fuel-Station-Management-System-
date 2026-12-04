
from backend.database.db import (
    initialize_database,
    get_connection
)


def insert_sample_data():

    with get_connection() as connection:

        # Insert fuel tanks
        tanks = [
            ("Petrol", 5000, 10000),
            ("Diesel", 4000, 8000),
            ("Premium", 2000, 5000)
        ]

        connection.executemany(
            """
            INSERT OR IGNORE INTO tanks
            (fuel_type, current_liters, max_capacity)
            VALUES (?, ?, ?)
            """,
            tanks
        )

        # Insert dispenser nozzles
        nozzles = [
            (1, "Petrol Nozzle 1"),
            (2, "Diesel Nozzle 1"),
            (3, "Premium Nozzle 1")
        ]

        connection.executemany(
            """
            INSERT OR IGNORE INTO nozzles
            (tank_id, dispenser_name)
            VALUES (?, ?)
            """,
            nozzles
        )

    print("Sample data inserted successfully!")


def main():

    initialize_database()
    insert_sample_data()

    print("Fuel Station Backend Ready!")


if __name__ == "__main__":
    main()
