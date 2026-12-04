
from backend.database.db import get_connection


connection = get_connection()

try:
    connection.execute("BEGIN IMMEDIATE")

    tanks = [
        ("Petrol", 5000, 10000),
        ("Diesel", 4000, 8000),
        ("Premium", 2000, 5000)
    ]

    for fuel, current, capacity in tanks:
        connection.execute(
            """
            INSERT OR IGNORE INTO tanks
            (fuel_type, current_liters, max_capacity)
            VALUES (?, ?, ?)
            """,
            (fuel, current, capacity)
        )

    for fuel, dispenser in [
        ("Petrol", "Petrol Nozzle 1"),
        ("Diesel", "Diesel Nozzle 1"),
        ("Premium", "Premium Nozzle 1")
    ]:
        tank = connection.execute(
            "SELECT tank_id FROM tanks WHERE fuel_type = ?",
            (fuel,)
        ).fetchone()

        connection.execute(
            """
            INSERT OR IGNORE INTO nozzles
            (tank_id, dispenser_name)
            VALUES (?, ?)
            """,
            (tank[0], dispenser)
        )

    connection.commit()
    print("Sample tanks and nozzles created successfully!")

except Exception:
    connection.rollback()
    raise

finally:
    connection.close()
