
from backend.database.db import get_connection
import math


def record_fuel_sale(
    nozzle_id,
    shift_date,
    shift_name,
    start_reading,
    end_reading,
    fuel_price
):
    # Convert inputs to numbers
    try:
        start_reading = float(start_reading)
        end_reading = float(end_reading)
        fuel_price = float(fuel_price)
        nozzle_id = int(nozzle_id)
    except (ValueError, TypeError):
        raise ValueError("Please enter valid numeric readings and fuel price.")

    # Validate readings and price
    if start_reading < 0:
        raise ValueError("Start reading cannot be negative.")

    if end_reading <= start_reading:
        raise ValueError("End reading must be greater than start reading.")

    if fuel_price <= 0:
        raise ValueError("Fuel price must be greater than zero.")

    if not shift_name or not shift_name.strip():
        raise ValueError("Please select a shift.")

    liters_dispensed = end_reading - start_reading
    total_sales_amount = liters_dispensed * fuel_price

    connection = get_connection()

    try:
        # Lock database for a safe stock update
        connection.execute("BEGIN IMMEDIATE")

        # Find the tank connected to this nozzle
        nozzle = connection.execute(
            """
            SELECT n.tank_id, t.fuel_type, t.current_liters
            FROM nozzles n
            JOIN tanks t ON n.tank_id = t.tank_id
            WHERE n.nozzle_id = ?
            """,
            (nozzle_id,)
        ).fetchone()

        if nozzle is None:
            raise ValueError("Selected nozzle was not found.")

        tank_id, fuel_type, current_stock = nozzle

        # Check the previous meter reading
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

        if previous is not None:
            previous_end = float(previous[0])

            if not math.isclose(
                start_reading,
                previous_end,
                rel_tol=0,
                abs_tol=0.01
            ):
                raise ValueError(
                    f"Start reading must match the previous end reading "
                    f"({previous_end:.2f})."
                )

        # Check available stock
        if liters_dispensed > current_stock:
            raise ValueError(
                f"Insufficient {fuel_type} stock. "
                f"Available: {current_stock:.2f} L"
            )

        remaining_stock = current_stock - liters_dispensed

        # Deduct fuel from the tank
        connection.execute(
            """
            UPDATE tanks
            SET current_liters = ?
            WHERE tank_id = ?
            """,
            (remaining_stock, tank_id)
        )

        # Save the sale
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
            "total_sales_amount": total_sales_amount,
            "remaining_stock": remaining_stock
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
