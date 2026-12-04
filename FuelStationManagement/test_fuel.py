
from backend.services.fuel_service import record_fuel_sale

try:
    result = record_fuel_sale(
        nozzle_id=1,
        shift_date="2026-11-24",
        shift_name="Morning",
        start_reading=1050,
        end_reading=1100,
        fuel_price=103
    )

    print("Fuel sale recorded successfully!")
    print(result)

except Exception as error:
    print("Error:", error)
