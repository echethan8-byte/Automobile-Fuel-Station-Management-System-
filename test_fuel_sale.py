
from backend.services.fuel_service import record_fuel_sale

try:
    result = record_fuel_sale(
        nozzle_id=1,
        shift_date="2026-11-24",
        shift_name="Morning",
        start_reading=0,
        end_reading=100,
        fuel_price=100
    )

    print("Fuel sale recorded successfully!")
    print(result)

except Exception as error:
    print("Sale failed:", error)
