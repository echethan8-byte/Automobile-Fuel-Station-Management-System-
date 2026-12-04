
from backend.database.db import get_connection


def get_daily_summary(shift_date):
    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT
                n.dispenser_name,
                t.fuel_type,
                d.shift_name,
                SUM(d.liters_dispensed) AS total_liters,
                d.fuel_price,
                SUM(d.total_sales_amount) AS total_sales
            FROM daily_readings d
            JOIN nozzles n ON d.nozzle_id = n.nozzle_id
            JOIN tanks t ON n.tank_id = t.tank_id
            WHERE d.shift_date = ?
            GROUP BY
                n.dispenser_name,
                t.fuel_type,
                d.shift_name,
                d.fuel_price
            ORDER BY
                t.fuel_type,
                d.shift_name
            """,
            (shift_date,)
        ).fetchall()

        return rows

    finally:
        connection.close()
