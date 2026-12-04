
from backend.services.report_service import get_daily_summary

rows = get_daily_summary("2026-11-24")

print("\nDAILY FUEL SALES SUMMARY")
print("-" * 65)

for row in rows:
    dispenser, fuel, shift, liters, price, sales = row

    print(f"Dispenser: {dispenser}")
    print(f"Fuel: {fuel}")
    print(f"Shift: {shift}")
    print(f"Liters Sold: {liters}")
    print(f"Fuel Price: Rs. {price}")
    print(f"Total Sales: Rs. {sales}")
    print("-" * 65)
