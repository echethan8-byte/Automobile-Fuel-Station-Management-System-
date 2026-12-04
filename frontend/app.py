import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

from backend.database.db import get_connection
from backend.services.audit_service import record_audit
from backend.services.fuel_service import record_fuel_sale
from backend.services.report_service import get_daily_summary
from backend.services.stock_service import add_fuel_stock
from frontend.stock_history import StockHistoryWindow
from frontend.reports import ReportsWindow
from frontend.login import LoginWindow
from frontend.user_management import UserManagementWindow


class FuelStationApp:

    def __init__(self, root, user, on_logout):
        self.root = root
        self.user = user
        self.on_logout = on_logout
        self.root.title("Automobile Fuel Station - Management System")
        self.root.resizable(True, True)
        self.root.geometry("1100x900")
        self.root.minsize(950, 750)
        try:
            self.root.state("zoomed")
        except tk.TclError:
            self.root.attributes("-fullscreen", True)

        self.create_widgets()
        self.load_stock_dashboard()
        self.load_dispensers()
        self.load_daily_report()

    def write_audit(self, action, entity_type, details):
        try:
            record_audit(
                self.user,
                action,
                entity_type,
                details
            )
        except Exception as error:
            messagebox.showwarning(
                "Audit Logging Warning",
                "The transaction was saved, but its audit record "
                f"could not be saved.\n\nDetails: {error}",
                parent=self.root
            )

    def _on_mousewheel(self, event):
        if not (hasattr(self, "canvas") and self.canvas.winfo_exists()):
            return
        if event.widget.winfo_toplevel() is not self.root:
            return
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def create_widgets(self):
        container = ttk.Frame(self.root)
        container.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(container, highlightthickness=0)
        scrollbar = ttk.Scrollbar(
            container,
            orient="vertical",
            command=self.canvas.yview
        )
        self.canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.content_frame = ttk.Frame(self.canvas)
        self.canvas_window = self.canvas.create_window(
            (0, 0),
            window=self.content_frame,
            anchor="nw"
        )

        self.content_frame.bind(
            "<Configure>",
            lambda _event: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )
        self.canvas.bind(
            "<Configure>",
            lambda event: self.canvas.itemconfigure(
                self.canvas_window,
                width=event.width
            )
        )
        self.root.bind_all("<MouseWheel>", self._on_mousewheel)

        title = ttk.Label(
            self.content_frame,
            text="AUTOMOBILE FUEL STATION",
            font=("Arial", 22, "bold")
        )
        title.pack(pady=12)

        subtitle = ttk.Label(
            self.content_frame,
            text="Dispenser Management & Daily Stock Ledger"
        )
        subtitle.pack(pady=2)

        user_bar = ttk.Frame(self.content_frame)
        user_bar.pack(fill="x", padx=20, pady=5)

        ttk.Label(
            user_bar,
            text=f"Logged in: {self.user['username']} | Role: {self.user['role']}"
        ).pack(side="left")

        ttk.Button(
            user_bar,
            text="Logout",
            command=self.logout
        ).pack(side="right")

        if self.user.get("role") == "ADMIN":
            ttk.Button(
                user_bar,
                text="User Management",
                command=self.open_user_management
            ).pack(side="right", padx=10)

            ttk.Button(
                user_bar,
                text="Audit Log",
                command=self.open_audit_log
            ).pack(side="right", padx=10)

        # Current stock dashboard
        self.stock_frame = ttk.LabelFrame(
            self.content_frame,
            text="Current Fuel Stock",
            padding=15
        )
        self.stock_frame.pack(fill="x", padx=20, pady=10)

        if self.user.get("role") == "ADMIN":
            # Stock history button
            history_bar = ttk.Frame(self.content_frame)
            history_bar.pack(fill="x", padx=20, pady=5)

            ttk.Button(
                history_bar,
                text="View Stock Transaction History",
                command=self.open_stock_history
            ).pack(side="right")

            ttk.Button(
                history_bar,
                text="Financial Reports",
                command=self.open_reports
            ).pack(side="right", padx=10)

        if self.user.get("role") == "ADMIN":
            # Fuel delivery section
            delivery_frame = ttk.LabelFrame(
                self.content_frame,
                text="Fuel Stock Purchase / Tanker Delivery",
                padding=15
            )
            delivery_frame.pack(fill="x", padx=20, pady=10)

            ttk.Label(delivery_frame, text="Fuel Type").grid(
                row=0, column=0, padx=10, pady=10
            )

            self.delivery_fuel = ttk.Combobox(
                delivery_frame,
                values=["Petrol", "Diesel", "Premium"],
                state="readonly",
                width=18
            )
            self.delivery_fuel.grid(row=0, column=1, padx=5)
            self.delivery_fuel.set("Petrol")

            ttk.Label(delivery_frame, text="Delivery Quantity (Litres)").grid(
                row=0, column=2, padx=10
            )

            self.delivery_liters = ttk.Entry(
                delivery_frame,
                width=20
            )
            self.delivery_liters.grid(row=0, column=3, padx=5)

            ttk.Label(delivery_frame, text="Supplier / Tanker Details").grid(
                row=1, column=0, padx=10, pady=10
            )

            self.supplier_name = ttk.Entry(
                delivery_frame,
                width=25
            )
            self.supplier_name.grid(
                row=1, column=1, columnspan=2, padx=5, sticky="w"
            )

            ttk.Button(
                delivery_frame,
                text="Save Fuel Delivery",
                command=self.save_delivery
            ).grid(row=1, column=3, padx=10, pady=10)

        # Fuel sale section
        form = ttk.LabelFrame(
            self.content_frame,
            text="Fuel Sale Entry",
            padding=15
        )
        form.pack(fill="x", padx=20, pady=10)

        ttk.Label(form, text="Fuel Type").grid(
            row=0, column=0, padx=10, pady=10
        )

        self.fuel_type = ttk.Combobox(
            form,
            values=["Petrol", "Diesel", "Premium"],
            state="readonly",
            width=18
        )
        self.fuel_type.grid(row=0, column=1)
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
            state="readonly",
            width=18
        )
        self.dispenser.grid(row=0, column=3)
        self.dispenser.bind(
            "<<ComboboxSelected>>",
            self.on_dispenser_change
        )

        ttk.Label(form, text="Start Reading").grid(
            row=1, column=0, padx=10, pady=10
        )

        self.start_reading = ttk.Entry(form, width=20)
        self.start_reading.grid(row=1, column=1)

        ttk.Label(form, text="End Reading").grid(
            row=1, column=2, padx=10
        )

        self.end_reading = ttk.Entry(form, width=20)
        self.end_reading.grid(row=1, column=3)

        ttk.Label(form, text="Fuel Price (₹/L)").grid(
            row=2, column=0, padx=10, pady=10
        )

        self.fuel_price = ttk.Entry(form, width=20)
        self.fuel_price.grid(row=2, column=1)

        ttk.Label(form, text="Shift").grid(
            row=2, column=2, padx=10
        )

        self.shift = ttk.Combobox(
            form,
            values=["Morning", "Afternoon", "Evening"],
            state="readonly",
            width=18
        )
        self.shift.grid(row=2, column=3)
        self.shift.set("Morning")

        self.calculation_label = ttk.Label(
            form,
            text="Enter readings and fuel price",
            font=("Arial", 12, "bold")
        )
        self.calculation_label.grid(
            row=3, column=0, columnspan=4, pady=12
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
        ).grid(
            row=4, column=1, columnspan=2, pady=10
        )

        # Daily sales report
        report_frame = ttk.LabelFrame(
            self.content_frame,
            text="Daily Fuel Sales Summary",
            padding=12
        )
        report_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        columns = (
            "dispenser",
            "fuel",
            "shift",
            "liters",
            "price",
            "sales"
        )

        self.tree = ttk.Treeview(
            report_frame,
            columns=columns,
            show="headings",
            height=6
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
            self.tree.column(column, width=145)

        self.tree.pack(fill="both", expand=True)

    def load_stock_dashboard(self):

        for widget in self.stock_frame.winfo_children():
            widget.destroy()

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

        for index, row in enumerate(rows):
            fuel, current, capacity = row

            card = ttk.Frame(
                self.stock_frame,
                padding=10,
                relief="ridge"
            )
            card.grid(
                row=0,
                column=index,
                padx=15,
                pady=5,
                sticky="nsew"
            )

            ttk.Label(
                card,
                text=fuel,
                font=("Arial", 13, "bold")
            ).pack(pady=5)

            ttk.Label(
                card,
                text=f"{current:,.2f} / {capacity:,.2f} L",
                font=("Arial", 12)
            ).pack(pady=5)

            percentage = current / capacity * 100 if capacity else 0

            ttk.Label(
                card,
                text=f"{percentage:.1f}% Full"
            ).pack(pady=3)

            self.stock_frame.columnconfigure(index, weight=1)

    def logout(self):
        if messagebox.askyesno(
            "Logout",
            "Are you sure you want to logout?",
            parent=self.root
        ):
            self.on_logout()

    def require_admin(self):
        if self.user.get("role") != "ADMIN":
            messagebox.showwarning(
                "Permission Denied",
                "This feature is available to administrators only.",
                parent=self.root
            )
            return False
        return True

    def open_user_management(self):
        if not self.require_admin():
            return

        user_window = tk.Toplevel(self.root)
        UserManagementWindow(user_window, self.user)

    def open_audit_log(self):
        if not self.require_admin():
            return

        audit_window = tk.Toplevel(self.root)
        from frontend.audit_log import AuditLogWindow
        AuditLogWindow(audit_window)

    def open_reports(self):
        if not self.require_admin():
            return

        reports_window = tk.Toplevel(self.root)
        ReportsWindow(reports_window)

    def open_stock_history(self):
        if not self.require_admin():
            return

        history_window = tk.Toplevel(self.root)
        StockHistoryWindow(history_window)

    def save_delivery(self):
        if not self.require_admin():
            return

        try:
            fuel_type = self.delivery_fuel.get()
            liters = self.delivery_liters.get()
            supplier = self.supplier_name.get().strip()

            if not fuel_type:
                raise ValueError("Please select a fuel type.")

            if not liters.strip():
                raise ValueError("Please enter delivery quantity.")

            if not supplier:
                raise ValueError("Please enter supplier or tanker details.")

            result = add_fuel_stock(
                fuel_type=fuel_type,
                liters=liters,
                delivery_date=date.today().isoformat(),
                supplier_name=supplier
            )

            self.write_audit(
                self.user,
                "FUEL_DELIVERY",
                "STOCK",
                f"Received {result['delivered_liters']:.2f} L "
                f"of {result['fuel_type']} from {supplier}."
            )

            messagebox.showinfo(
                "Delivery Saved Successfully",
                f"Fuel Type: {result['fuel_type']}\n"
                f"Delivered: {result['delivered_liters']:.2f} L\n"
                f"Updated Stock: {result['new_stock']:.2f} L\n"
                f"Tank Capacity: {result['max_capacity']:.2f} L"
            )

            self.delivery_liters.delete(0, tk.END)
            self.supplier_name.delete(0, tk.END)
            self.load_stock_dashboard()

        except (ValueError, TypeError) as error:
            messagebox.showerror("Invalid Delivery", str(error))

        except Exception as error:
            messagebox.showerror("Delivery Error", str(error))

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
                """,
                (self.fuel_type.get(),)
            ).fetchall()

            self.dispenser["values"] = [row[0] for row in rows]

            if rows:
                self.dispenser.current(0)
            else:
                self.dispenser.set("")

        finally:
            connection.close()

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
            0,
            str(row[0]) if row else "0"
        )

        self.calculate_sale()

    def calculate_sale(self, event=None):

        try:
            start = float(self.start_reading.get())
            end = float(self.end_reading.get())
            price = float(self.fuel_price.get())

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
                text="Enter valid readings and fuel price"
            )

    def load_daily_report(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        rows = get_daily_summary(date.today().isoformat())

        for row in rows:
            self.tree.insert("", "end", values=row)

    def save_sale(self):

        try:
            name = self.dispenser.get()

            if not name:
                raise ValueError("Select a dispenser.")

            connection = get_connection()

            try:
                nozzle = connection.execute(
                    """
                    SELECT nozzle_id, fuel_type
                    FROM nozzles
                    JOIN tanks USING(tank_id)
                    WHERE dispenser_name = ?
                    """,
                    (name,)
                ).fetchone()
            finally:
                connection.close()

            if nozzle is None or nozzle[1] != self.fuel_type.get():
                raise ValueError("Invalid dispenser selection.")

            result = record_fuel_sale(
                nozzle_id=nozzle[0],
                shift_date=date.today().isoformat(),
                shift_name=self.shift.get(),
                start_reading=self.start_reading.get(),
                end_reading=self.end_reading.get(),
                fuel_price=self.fuel_price.get()
            )

            self.write_audit(
                self.user,
                "FUEL_SALE",
                "SALE",
                f"{result['liters_dispensed']:.2f} L of "
                f"{self.fuel_type.get()} sold through {name}; "
                f"shift: {self.shift.get()}; "
                f"amount: Rs. {result['total_sales_amount']:.2f}."
            )

            messagebox.showinfo(
                "Sale Saved Successfully",
                f"Fuel Sold: {result['liters_dispensed']:.2f} L\n"
                f"Total Sales: ₹{result['total_sales_amount']:.2f}\n"
                f"Remaining Stock: {result['remaining_stock']:.2f} L"
            )

            self.end_reading.delete(0, tk.END)
            self.load_last_reading()
            self.load_daily_report()
            self.load_stock_dashboard()

        except (ValueError, TypeError) as error:
            messagebox.showerror("Invalid Entry", str(error))

        except Exception as error:
            messagebox.showerror("Application Error", str(error))


if __name__ == "__main__":
    root = tk.Tk()

    def on_login_success(user):
        root.deiconify()
        root.title("Automobile Fuel Station - Management System")
        root.geometry("1100x900")
        root.app = FuelStationApp(root, user, show_login)

    def show_login():
        for widget in root.winfo_children():
            widget.destroy()

        root.deiconify()
        try:
            root.state("normal")
        except tk.TclError:
            root.attributes("-fullscreen", False)
        root.title("Automobile Fuel Station - Login")
        root.geometry("420x320")
        root.resizable(False, False)

        root.login = LoginWindow(root, on_login_success)

    show_login()
    root.mainloop()
