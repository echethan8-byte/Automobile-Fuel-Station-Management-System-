
from backend.database.db import get_connection


def add_fuel_stock(fuel_type, liters, delivery_date, supplier_name):
    liters = float(liters)

    if liters <= 0:
        raise ValueError("Delivery litres must be greater than zero.")

    if not supplier_name.strip():
        raise ValueError("Please enter supplier or tanker details.")

    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        tank = connection.execute(
            """
            SELECT tank_id, current_liters, max_capacity
            FROM tanks
            WHERE fuel_type = ?
            """,
            (fuel_type,)
        ).fetchone()

        if tank is None:
            raise ValueError("Fuel tank not found.")

        tank_id, current_stock, max_capacity = tank
        new_stock = current_stock + liters

        if new_stock > max_capacity:
            raise ValueError(
                f"Delivery exceeds tank capacity. "
                f"Available space: {max_capacity - current_stock:.2f} L"
            )

        connection.execute(
            """
            UPDATE tanks
            SET current_liters = ?
            WHERE tank_id = ?
            """,
            (new_stock, tank_id)
        )

        connection.execute(
            """
            INSERT INTO stock_transactions (
                tank_id, transaction_type, liters,
                transaction_date, notes
            )
            VALUES (?, 'PURCHASE', ?, ?, ?)
            """,
            (tank_id, liters, delivery_date, supplier_name)
        )

        connection.commit()

        return {
            "fuel_type": fuel_type,
            "delivered_liters": liters,
            "new_stock": new_stock,
            "max_capacity": max_capacity
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_stock_transactions():
    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT
                st.transaction_id,
                t.fuel_type,
                st.transaction_type,
                st.liters,
                st.transaction_date,
                st.notes
            FROM stock_transactions st
            JOIN tanks t ON st.tank_id = t.tank_id
            ORDER BY st.transaction_id DESC
            """
        ).fetchall()

        return rows

    finally:
        connection.close()

