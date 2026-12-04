
from backend.database.db import get_connection


def record_fuel_sale(
    nozzle_id,
    shift_date,
    shift_name,
    start_reading,
    end_reading,
    fuel_price
):
    """
    Record a fuel sale, update tank stock,
    and save the daily dispenser reading.
    """

    # Convert inputs to numbers
    start_reading = float(start_reading)
    end_reading = float(end_reading)
    fuel_price = float(fuel_price)

    # Validate meter readings and price
    if start_reading < 0:
        raise ValueError("Start reading cannot be negative.")

    if end_reading <= start_reading:
        raise ValueError("End reading must be greater than start reading.")

    if fuel_price <= 0:
        raise ValueError("Fuel price must be greater than zero.")

    # Calculate fuel dispensed and sales
    liters_dispensed = end_reading - start_reading
    total_sales_amount = liters_dispensed * fuel_price

    # Connect to database
    connection = get_connection()

    try:
        # Start database transaction
        connection.execute("BEGIN IMMEDIATE")

        # Find the tank connected to this nozzle
        nozzle = connection.execute(
            """
            SELECT tank_id
            FROM nozzles
            WHERE nozzle_id = ?
            """,
            (nozzle_id,)
        ).fetchone()

        if nozzle is None:
            raise ValueError("Invalid nozzle ID.")

        tank_id = nozzle[0]

        # Check current tank stock
        tank = connection.execute(
            """
            SELECT current_liters
            FROM tanks
            WHERE tank_id = ?
            """,
            (tank_id,)
        ).fetchone()

        if tank is None:
            raise ValueError("Tank not found.")

        current_stock = tank[0]

        if liters_dispensed > current_stock:
            raise ValueError(
                f"Insufficient stock. Available: {current_stock} liters."
            )

        # Check previous meter reading for this nozzle
        previous = connection.execute(
            """
            SELECT end_reading
            FROM daily_readings
            WHERE nozzle_id = ?
            ORDER BY reading_id DESC
            LIMIT 1
            """,
            (nozzle_id,)
        ).fetchone()

        if previous is not None and start_reading != previous[0]:
            raise ValueError(
                f"Start reading must match the previous end reading "
                f"({previous[0]})."
            )

        # Reduce tank stock
        connection.execute(
            """
            UPDATE tanks
            SET current_liters = current_liters - ?
            WHERE tank_id = ?
            """,
            (liters_dispensed, tank_id)
        )

        # Save daily reading
        connection.execute(
            """
            INSERT INTO daily_readings (
                nozzle_id,
                shift_date,
                shift_name,
                start_reading,
                end_reading,
                liters_dispensed,
                fuel_price,
                total_sales_amount
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                nozzle_id,
                shift_date,
                shift_name,
                start_reading,
                end_reading,
                liters_dispensed,
                fuel_price,
                total_sales_amount
            )
        )

        connection.commit()

        return {
            "liters_dispensed": liters_dispensed,
            "fuel_price": fuel_price,
            "total_sales_amount": total_sales_amount,
            "remaining_stock": current_stock - liters_dispensed
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

