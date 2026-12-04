
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

from backend.database.db import get_connection
from backend.services.fuel_service import record_fuel_sale
from backend.services.report_service import get_daily_summary


class FuelStationApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Automobile Fuel Station Management")
        self.root.geometry("1150x750")
        self.root.configure(bg="#f2f4f7")

        self.create_widgets()
        self.load_dispensers()
        self.load_daily_report()

    def create_widgets(self):

        title = tk.Label(
            self.root,
            text="AUTOMOBILE FUEL STATION MANAGEMENT",
            font=("Arial", 20, "bold"),
            bg="#17365D",
            fg="white",
            pady=20
        )
        title.pack(fill="x")

        self.stock_frame = ttk.LabelFrame(
            self.root,
            text="CURRENT FUEL STOCK",
            padding=10
        )
        self.stock_frame.pack(fill="x", padx=20, pady=10)

        self.load_stock_dashboard()

        form = ttk.LabelFrame(
            self.root,
            text="Fuel Sale Entry",
            padding=20
        )
        form.pack(fill="x", padx=20, pady=10)

        ttk.Label(form, text="Fuel Type").grid(
            row=0, column=0, padx=10, pady=10
        )

        self.fuel_type = ttk.Combobox(
            form,
            values=["Petrol", "Diesel", "Premium"],
            state="readonly"
        )
        self.fuel_type.grid(row=0, column=1, padx=10)
        self.fuel_type.set("Petrol")
        self.fuel_type.bind(
            "<<ComboboxSelected>>",
            self.on_fuel_change
        )

        ttk.Label(form, text="Dispenser").grid(
            row=0, column=2, padx=10
        )

        self.dispenser = ttk.Combobox(
            form,
            state="readonly"
        )
        self.dispenser.grid(row=0, column=3, padx=10)
        self.dispenser.bind(
            "<<ComboboxSelected>>",
            self.on_dispenser_change
        )

        ttk.Label(form, text="Start Reading").grid(
            row=1, column=0, padx=10, pady=10
        )

        self.start_reading = ttk.Entry(form)
        self.start_reading.grid(row=1, column=1)

        ttk.Label(form, text="End Reading").grid(
            row=1, column=2, padx=10
        )

        self.end_reading = ttk.Entry(form)
        self.end_reading.grid(row=1, column=3)

        ttk.Label(form, text="Fuel Price (₹/L)").grid(
            row=2, column=0, padx=10, pady=10
        )

        self.fuel_price = ttk.Entry(form)
        self.fuel_price.grid(row=2, column=1)

        ttk.Label(form, text="Shift").grid(
            row=2, column=2, padx=10
        )

        self.shift = ttk.Combobox(
            form,
            values=["Morning", "Afternoon", "Evening"],
            state="readonly"
        )
        self.shift.grid(row=2, column=3)
        self.shift.set("Morning")

        self.calculation_label = ttk.Label(
            form,
            text="Enter readings and fuel price",
            font=("Arial", 12, "bold")
        )
        self.calculation_label.grid(
            row=3, column=0, columnspan=4, pady=15
        )

        self.start_reading.bind(
            "<KeyRelease>", self.calculate_sale
        )
        self.end_reading.bind(
            "<KeyRelease>", self.calculate_sale
        )
        self.fuel_price.bind(
            "<KeyRelease>", self.calculate_sale
        )

        ttk.Button(
            form,
            text="Save Fuel Sale",
            command=self.save_sale
        ).grid(row=4, column=1, columnspan=2, pady=15)

        report_frame = ttk.LabelFrame(
            self.root,
            text="Daily Fuel Sales Summary",
            padding=15
        )
        report_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        columns = (
            "dispenser", "fuel", "shift",
            "liters", "price", "sales"
        )

        self.tree = ttk.Treeview(
            report_frame,
            columns=columns,
            show="headings"
        )

        headings = {
            "dispenser": "Dispenser",
            "fuel": "Fuel Type",
            "shift": "Shift",
            "liters": "Liters Sold",
            "price": "Price/Litre",
            "sales": "Total Sales"
        }

        for column, heading in headings.items():
            self.tree.heading(column, text=heading)
            self.tree.column(column, width=150)

        self.tree.pack(fill="both", expand=True)

    def load_stock_dashboard(self):

        connection = get_connection()

        try:
            rows = connection.execute(
                """
                SELECT fuel_type, current_liters, max_capacity
                FROM tanks
                ORDER BY tank_id
                """
            ).fetchall()
        finally:
            connection.close()

        for fuel, current, capacity in rows:
            percentage = current / capacity * 100

            ttk.Label(
                self.stock_frame,
                text=(
                    f"{fuel}: {current:,.0f} / "
                    f"{capacity:,.0f} L ({percentage:.1f}%)"
                ),
                font=("Arial", 11, "bold")
            ).pack(side="left", padx=20, pady=12)

    def on_fuel_change(self, event=None):
        self.load_dispensers()

    def on_dispenser_change(self, event=None):
        self.load_last_reading()

    def load_dispensers(self):

        connection = get_connection()

        try:
            rows = connection.execute(
                """
                SELECT n.dispenser_name
                FROM nozzles n
                JOIN tanks t ON n.tank_id = t.tank_id
                WHERE t.fuel_type = ?
                ORDER BY n.dispenser_name
                """,
                (self.fuel_type.get(),)
            ).fetchall()
        finally:
            connection.close()

        self.dispenser["values"] = [
            row[0] for row in rows
        ]

        if rows:
            self.dispenser.current(0)
        else:
            self.dispenser.set("")

        self.load_last_reading()

    def load_last_reading(self):

        name = self.dispenser.get()

        if not name:
            return

        connection = get_connection()

        try:
            row = connection.execute(
                """
                SELECT d.end_reading
                FROM daily_readings d
                JOIN nozzles n ON d.nozzle_id = n.nozzle_id
                WHERE n.dispenser_name = ?
                ORDER BY d.reading_id DESC
                LIMIT 1
                """,
                (name,)
            ).fetchone()
        finally:
            connection.close()

        self.start_reading.delete(0, tk.END)
        self.start_reading.insert(
            0, str(row[0]) if row else "0"
        )

        self.calculate_sale()

    def calculate_sale(self, event=None):

        try:
            start_text = self.start_reading.get().strip()
            end_text = self.end_reading.get().strip()
            price_text = self.fuel_price.get().strip()

            if not start_text or not end_text or not price_text:
                self.calculation_label.config(
                    text="Enter readings and fuel price"
                )
                return

            start = float(start_text)
            end = float(end_text)
            price = float(price_text)

            if start < 0 or end <= start or price <= 0:
                raise ValueError

            liters = end - start
            total = liters * price

            self.calculation_label.config(
                text=(
                    f"Liters: {liters:.2f} | "
                    f"Total Sales: ₹{total:.2f}"
                )
            )

        except (ValueError, TypeError):
            self.calculation_label.config(
                text="Please enter valid numbers"
            )

    def load_daily_report(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        rows = get_daily_summary(date.today().isoformat())

        for row in rows:
            dispenser, fuel, shift, liters, price, sales = row

            self.tree.insert(
                "",
                "end",
                values=(
                    dispenser,
                    fuel,
                    shift,
                    f"{liters:.2f}",
                    f"₹{price:.2f}",
                    f"₹{sales:.2f}"
                )
            )

    def refresh_stock(self):

        for widget in self.stock_frame.winfo_children():
            widget.destroy()

        self.load_stock_dashboard()

    def save_sale(self):

        try:
            name = self.dispenser.get()

            if not name:
                raise ValueError("Please select a dispenser.")

            connection = get_connection()

            try:
                nozzle = connection.execute(
                    """
                    SELECT n.nozzle_id, t.fuel_type
                    FROM nozzles n
                    JOIN tanks t ON n.tank_id = t.tank_id
                    WHERE n.dispenser_name = ?
                    """,
                    (name,)
                ).fetchone()
            finally:
                connection.close()

            if nozzle is None:
                raise ValueError("Dispenser not found.")

            nozzle_id, actual_fuel = nozzle

            if actual_fuel != self.fuel_type.get():
                raise ValueError("Fuel and dispenser do not match.")

            result = record_fuel_sale(
                nozzle_id=nozzle_id,
                shift_date=date.today().isoformat(),
                shift_name=self.shift.get(),
                start_reading=self.start_reading.get(),
                end_reading=self.end_reading.get(),
                fuel_price=self.fuel_price.get()
            )

            messagebox.showinfo(
                "Sale Saved",
                f"Fuel Sold: {result['liters_dispensed']:.2f} L\n"
                f"Total Sales: ₹{result['total_sales_amount']:.2f}\n"
                f"Remaining Stock: {result['remaining_stock']:.2f} L"
            )

            self.end_reading.delete(0, tk.END)
            self.load_last_reading()
            self.load_daily_report()
            self.refresh_stock()

        except (ValueError, TypeError) as error:
            messagebox.showerror("Invalid Entry", str(error))

        except Exception as error:
            messagebox.showerror("Application Error", str(error))


if __name__ == "__main__":
    root = tk.Tk()
    app = FuelStationApp(root)
    root.mainloop()

