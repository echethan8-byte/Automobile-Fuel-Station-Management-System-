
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
                SUM(d.liters_dispensed),
                d.fuel_price,
                SUM(d.total_sales_amount)
            FROM daily_readings d
            JOIN nozzles n ON d.nozzle_id = n.nozzle_id
            JOIN tanks t ON n.tank_id = t.tank_id
            WHERE d.shift_date = ?
            GROUP BY
                n.dispenser_name,
                t.fuel_type,
                d.shift_name,
                d.fuel_price
            ORDER BY t.fuel_type, d.shift_name
            """,
            (shift_date,)
        ).fetchall()

        return rows

    finally:
        connection.close()


def get_report_totals(start_date, end_date):
    connection = get_connection()

    try:
        row = connection.execute(
            """
            SELECT
                COALESCE(SUM(liters_dispensed), 0),
                COALESCE(SUM(total_sales_amount), 0),
                COUNT(*)
            FROM daily_readings
            WHERE shift_date BETWEEN ? AND ?
            """,
            (start_date, end_date)
        ).fetchone()

        return row

    finally:
        connection.close()


def get_fuel_wise_report(start_date, end_date):
    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT
                t.fuel_type,
                SUM(d.liters_dispensed),
                SUM(d.total_sales_amount)
            FROM daily_readings d
            JOIN nozzles n ON d.nozzle_id = n.nozzle_id
            JOIN tanks t ON n.tank_id = t.tank_id
            WHERE d.shift_date BETWEEN ? AND ?
            GROUP BY t.fuel_type
            ORDER BY t.fuel_type
            """,
            (start_date, end_date)
        ).fetchall()

        return rows

    finally:
        connection.close()


def get_shift_wise_report(start_date, end_date):
    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT
                d.shift_name,
                SUM(d.liters_dispensed),
                SUM(d.total_sales_amount),
                COUNT(*)
            FROM daily_readings d
            WHERE d.shift_date BETWEEN ? AND ?
            GROUP BY d.shift_name
            ORDER BY d.shift_name
            """,
            (start_date, end_date)
        ).fetchall()

        return rows

    finally:
        connection.close()

