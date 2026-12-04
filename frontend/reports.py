
import tkinter as tk
import csv
from tkinter import ttk, messagebox, filedialog
from datetime import date, datetime
import calendar

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)


from backend.services.report_service import (
    get_report_totals,
    get_fuel_wise_report,
    get_shift_wise_report
)


class ReportsWindow:

    def __init__(self, root):
        self.root = root
        self.root.title("Fuel Station - Financial Reports")
        self.root.geometry("1000x750")
        self.root.minsize(850, 600)

        self.create_widgets()
        self.show_today()

    def create_widgets(self):

        title = ttk.Label(
            self.root,
            text="DAILY & MONTHLY FINANCIAL REPORTS",
            font=("Arial", 20, "bold")
        )
        title.pack(pady=15)

        # Date filter section
        filter_frame = ttk.LabelFrame(
            self.root,
            text="Report Date Range",
            padding=15
        )
        filter_frame.pack(fill="x", padx=20, pady=10)

        today = date.today()

        ttk.Label(
            filter_frame,
            text="From Date (YYYY-MM-DD)"
        ).grid(row=0, column=0, padx=8, pady=8)

        self.start_date = ttk.Entry(
            filter_frame,
            width=16
        )
        self.start_date.grid(row=0, column=1, padx=8)

        ttk.Label(
            filter_frame,
            text="To Date (YYYY-MM-DD)"
        ).grid(row=0, column=2, padx=8)

        self.end_date = ttk.Entry(
            filter_frame,
            width=16
        )
        self.end_date.grid(row=0, column=3, padx=8)

        ttk.Button(
            filter_frame,
            text="Generate Report",
            command=self.generate_report
        ).grid(row=1, column=0, padx=8, pady=10)

        ttk.Button(
            filter_frame,
            text="Today",
            command=self.show_today
        ).grid(row=1, column=1, padx=8)

        ttk.Button(
            filter_frame,
            text="This Month",
            command=self.show_this_month
        ).grid(row=1, column=2, padx=8)

        ttk.Button(
            filter_frame,
            text="Export CSV",
            command=self.export_csv
        ).grid(row=1, column=3, padx=8)

        ttk.Button(
            filter_frame,
            text="Export PDF",
            command=self.export_pdf
        ).grid(row=1, column=4, padx=8)

        # Summary cards
        summary_frame = ttk.LabelFrame(
            self.root,
            text="Sales Overview",
            padding=15
        )
        summary_frame.pack(fill="x", padx=20, pady=10)

        self.liters_label = ttk.Label(
            summary_frame,
            text="Total Litres Sold: 0.00 L",
            font=("Arial", 13, "bold")
        )
        self.liters_label.pack(pady=5)

        self.revenue_label = ttk.Label(
            summary_frame,
            text="Total Revenue: ₹0.00",
            font=("Arial", 15, "bold")
        )
        self.revenue_label.pack(pady=5)

        self.transactions_label = ttk.Label(
            summary_frame,
            text="Number of Sales: 0",
            font=("Arial", 12)
        )
        self.transactions_label.pack(pady=5)

        # Fuel-wise report
        fuel_frame = ttk.LabelFrame(
            self.root,
            text="Fuel-wise Sales",
            padding=10
        )
        fuel_frame.pack(fill="x", padx=20, pady=8)

        fuel_columns = ("fuel", "liters", "revenue")

        self.fuel_tree = ttk.Treeview(
            fuel_frame,
            columns=fuel_columns,
            show="headings",
            height=3
        )

        self.fuel_tree.heading("fuel", text="Fuel Type")
        self.fuel_tree.heading("liters", text="Litres Sold")
        self.fuel_tree.heading("revenue", text="Total Revenue")

        self.fuel_tree.column("fuel", width=200)
        self.fuel_tree.column("liters", width=200)
        self.fuel_tree.column("revenue", width=250)

        self.fuel_tree.pack(fill="x")

        # Shift-wise report
        shift_frame = ttk.LabelFrame(
            self.root,
            text="Shift-wise Sales",
            padding=10
        )
        shift_frame.pack(fill="both", expand=True, padx=20, pady=8)

        shift_columns = (
            "shift",
            "liters",
            "revenue",
            "transactions"
        )

        self.shift_tree = ttk.Treeview(
            shift_frame,
            columns=shift_columns,
            show="headings",
            height=5
        )

        headings = {
            "shift": "Shift",
            "liters": "Litres Sold",
            "revenue": "Total Revenue",
            "transactions": "Number of Sales"
        }

        for column, heading in headings.items():
            self.shift_tree.heading(column, text=heading)
            self.shift_tree.column(column, width=180)

        self.shift_tree.pack(fill="both", expand=True)

    def set_dates(self, start, end):

        self.start_date.delete(0, tk.END)
        self.start_date.insert(0, start)

        self.end_date.delete(0, tk.END)
        self.end_date.insert(0, end)

        self.generate_report()

    def show_today(self):
        today = date.today().isoformat()
        self.set_dates(today, today)

    def show_this_month(self):

        today = date.today()
        first_day = today.replace(day=1)

        self.set_dates(
            first_day.isoformat(),
            today.isoformat()
        )

    def export_csv(self):

        start = self.start_date.get().strip()
        end = self.end_date.get().strip()

        try:
            start_obj = datetime.strptime(start, "%Y-%m-%d").date()
            end_obj = datetime.strptime(end, "%Y-%m-%d").date()

            if start_obj > end_obj:
                raise ValueError("From Date cannot be after To Date.")

            if end_obj > date.today():
                raise ValueError("Report dates cannot be in the future.")

            totals = get_report_totals(start, end)
            fuel_rows = get_fuel_wise_report(start, end)
            shift_rows = get_shift_wise_report(start, end)

            filename = filedialog.asksaveasfilename(
                title="Save CSV Financial Report",
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv")],
                initialfile=f"Fuel_Report_{start}_to_{end}.csv"
            )

            if not filename:
                return

            with open(
                filename, "w", newline="", encoding="utf-8-sig"
            ) as file:
                writer = csv.writer(file)

                writer.writerow(["AUTOMOBILE FUEL STATION"])
                writer.writerow(["Financial Sales Report"])
                writer.writerow(["From Date", start])
                writer.writerow(["To Date", end])
                writer.writerow([])
                writer.writerow(["SALES OVERVIEW"])
                writer.writerow(["Total Litres Sold", totals[0]])
                writer.writerow(["Total Revenue", totals[1]])
                writer.writerow(["Number of Sales", totals[2]])
                writer.writerow([])
                writer.writerow(["FUEL-WISE SALES"])
                writer.writerow(["Fuel Type", "Litres Sold", "Revenue"])

                for row in fuel_rows:
                    writer.writerow(row)

                writer.writerow([])
                writer.writerow(["SHIFT-WISE SALES"])
                writer.writerow([
                    "Shift", "Litres Sold", "Revenue", "Number of Sales"
                ])

                for row in shift_rows:
                    writer.writerow(row)

            messagebox.showinfo(
                "CSV Export Successful",
                "Your CSV report was saved successfully."
            )

        except Exception as error:
            messagebox.showerror("CSV Export Error", str(error))

    def export_pdf(self):

        start = self.start_date.get().strip()
        end = self.end_date.get().strip()

        try:
            start_obj = datetime.strptime(start, "%Y-%m-%d").date()
            end_obj = datetime.strptime(end, "%Y-%m-%d").date()

            if start_obj > end_obj:
                raise ValueError("From Date cannot be after To Date.")

            if end_obj > date.today():
                raise ValueError("Report dates cannot be in the future.")

            totals = get_report_totals(start, end)
            fuel_rows = get_fuel_wise_report(start, end)
            shift_rows = get_shift_wise_report(start, end)

            filename = filedialog.asksaveasfilename(
                title="Save PDF Financial Report",
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf")],
                initialfile=f"Fuel_Report_{start}_to_{end}.pdf"
            )

            if not filename:
                return

            document = SimpleDocTemplate(
                filename,
                pagesize=A4,
                rightMargin=18 * mm,
                leftMargin=18 * mm,
                topMargin=18 * mm,
                bottomMargin=18 * mm
            )

            styles = getSampleStyleSheet()
            story = []

            story.append(Paragraph(
                "AUTOMOBILE FUEL STATION",
                styles["Title"]
            ))
            story.append(Paragraph(
                "Daily and Monthly Financial Report",
                styles["Heading2"]
            ))
            story.append(Spacer(1, 8))

            story.append(Paragraph(
                f"Report Period: {start} to {end}",
                styles["Normal"]
            ))
            story.append(Paragraph(
                f"Generated On: {date.today().isoformat()}",
                styles["Normal"]
            ))
            story.append(Spacer(1, 15))

            story.append(Paragraph("SALES OVERVIEW", styles["Heading2"]))

            overview = [
                ["Description", "Value"],
                ["Total Litres Sold", f"{totals[0]:,.2f} L"],
                ["Total Revenue", f"Rs. {totals[1]:,.2f}"],
                ["Number of Sales", str(totals[2])]
            ]

            overview_table = Table(
                overview,
                colWidths=[75 * mm, 75 * mm]
            )
            overview_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#24476B")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 8),
            ]))
            story.append(overview_table)
            story.append(Spacer(1, 18))

            story.append(Paragraph("FUEL-WISE SALES", styles["Heading2"]))

            fuel_data = [
                ["Fuel Type", "Litres Sold", "Revenue"]
            ]

            for row in fuel_rows:
                fuel_data.append([
                    str(row[0]),
                    f"{row[1]:,.2f}",
                    f"Rs. {row[2]:,.2f}"
                ])

            fuel_table = Table(
                fuel_data,
                colWidths=[50 * mm, 50 * mm, 50 * mm],
                repeatRows=1
            )
            fuel_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#24476B")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 8),
            ]))
            story.append(fuel_table)
            story.append(Spacer(1, 18))

            story.append(Paragraph("SHIFT-WISE SALES", styles["Heading2"]))

            shift_data = [[
                "Shift", "Litres Sold", "Revenue", "Sales Count"
            ]]

            for row in shift_rows:
                shift_data.append([
                    str(row[0]),
                    f"{row[1]:,.2f}",
                    f"Rs. {row[2]:,.2f}",
                    str(row[3])
                ])

            shift_table = Table(
                shift_data,
                colWidths=[35 * mm, 40 * mm, 45 * mm, 35 * mm],
                repeatRows=1
            )
            shift_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#24476B")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 8),
            ]))
            story.append(shift_table)

            document.build(story)

            messagebox.showinfo(
                "PDF Export Successful",
                "Your PDF report was saved successfully."
            )

        except Exception as error:
            messagebox.showerror("PDF Export Error", str(error))

    def generate_report(self):

        start = self.start_date.get().strip()
        end = self.end_date.get().strip()

        try:
            start_obj = datetime.strptime(
                start, "%Y-%m-%d"
            ).date()

            end_obj = datetime.strptime(
                end, "%Y-%m-%d"
            ).date()

            if start_obj > end_obj:
                raise ValueError(
                    "From Date cannot be after To Date."
                )

            if end_obj > date.today():
                raise ValueError(
                    "Report dates cannot be in the future."
                )

            totals = get_report_totals(start, end)
            fuel_rows = get_fuel_wise_report(start, end)
            shift_rows = get_shift_wise_report(start, end)

            total_liters, total_revenue, count = totals

            self.liters_label.config(
                text=f"Total Litres Sold: {total_liters:.2f} L"
            )

            self.revenue_label.config(
                text=f"Total Revenue: ₹{total_revenue:.2f}"
            )

            self.transactions_label.config(
                text=f"Number of Sales: {count}"
            )

            for item in self.fuel_tree.get_children():
                self.fuel_tree.delete(item)

            for row in fuel_rows:
                self.fuel_tree.insert(
                    "",
                    "end",
                    values=(
                        row[0],
                        f"{row[1]:.2f}",
                        f"₹{row[2]:.2f}"
                    )
                )

            for item in self.shift_tree.get_children():
                self.shift_tree.delete(item)

            for row in shift_rows:
                self.shift_tree.insert(
                    "",
                    "end",
                    values=(
                        row[0],
                        f"{row[1]:.2f}",
                        f"₹{row[2]:.2f}",
                        row[3]
                    )
                )

        except ValueError as error:
            messagebox.showerror(
                "Invalid Report Dates",
                str(error)
            )

        except Exception as error:
            messagebox.showerror(
                "Report Error",
                str(error)
            )


if __name__ == "__main__":
    root = tk.Tk()
    app = ReportsWindow(root)
    root.mainloop()
