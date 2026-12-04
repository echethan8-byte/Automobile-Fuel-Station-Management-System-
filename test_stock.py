from backend.services.stock_service import add_fuel_stock

try:
    result = add_fuel_stock(
        fuel_type="Petrol",
        liters=500,
        delivery_date="2026-11-24",
        supplier_name="Test Tanker 001"
    )

    print("Fuel delivery recorded successfully!")
    print(result)

except Exception as error:
    print("Error:", error)
