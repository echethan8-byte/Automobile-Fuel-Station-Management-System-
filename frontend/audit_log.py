import tkinter as tk
from tkinter import ttk, messagebox

from backend.services.audit_service import get_audit_logs


class AuditLogWindow:
    def __init__(self, window):
        self.window = window
        self.window.title("Administrator - Audit Log")
        self.window.geometry("1150x650")
        self.window.minsize(900, 500)

        self.all_logs = []
        self.create_widgets()
        self.load_logs()

    def create_widgets(self):
        main = ttk.Frame(self.window, padding=15)
        main.pack(fill="both", expand=True)

        ttk.Label(
            main,
            text="AUDIT LOG",
            font=("Arial", 18, "bold")
        ).pack(pady=8)

        ttk.Label(
            main,
            text="Search and review recorded activities"
        ).pack(pady=4)

        filters = ttk.LabelFrame(
            main,
            text="Search and Filters",
            padding=10
        )
        filters.pack(fill="x", pady=10)

        ttk.Label(filters, text="Username:").grid(
            row=0, column=0, padx=5, pady=5, sticky="w"
        )

        self.username_var = tk.StringVar()
        self.username_entry = ttk.Entry(
            filters,
            textvariable=self.username_var,
            width=18
        )
        self.username_entry.grid(
            row=0, column=1, padx=5, pady=5
        )

        ttk.Label(filters, text="Action:").grid(
            row=0, column=2, padx=5, pady=5, sticky="w"
        )

        self.action_var = tk.StringVar()
        self.action_box = ttk.Combobox(
            filters,
            textvariable=self.action_var,
            state="readonly",
            width=22
        )
        self.action_box.grid(
            row=0, column=3, padx=5, pady=5
        )

        ttk.Label(filters, text="Date (YYYY-MM-DD):").grid(
            row=1, column=0, padx=5, pady=5, sticky="w"
        )

        self.date_var = tk.StringVar()
        self.date_entry = ttk.Entry(
            filters,
            textvariable=self.date_var,
            width=18
        )
        self.date_entry.grid(
            row=1, column=1, padx=5, pady=5
        )

        ttk.Button(
            filters,
            text="Apply Filters",
            command=self.apply_filters
        ).grid(row=1, column=2, padx=5, pady=5)

        ttk.Button(
            filters,
            text="Clear Filters",
            command=self.clear_filters
        ).grid(row=1, column=3, padx=5, pady=5)

        columns = (
            "log_id",
            "username",
            "action",
            "entity_type",
            "entity_id",
            "details",
            "created_at"
        )

        table_frame = ttk.Frame(main)
        table_frame.pack(fill="both", expand=True, pady=10)

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        headings = {
            "log_id": "Log ID",
            "username": "Performed By",
            "action": "Action",
            "entity_type": "Category",
            "entity_id": "Affected ID",
            "details": "Details",
            "created_at": "Date and Time"
        }

        widths = {
            "log_id": 65,
            "username": 110,
            "action": 150,
            "entity_type": 90,
            "entity_id": 85,
            "details": 380,
            "created_at": 155
        }

        for column in columns:
            self.tree.heading(column, text=headings[column])
            self.tree.column(
                column,
                width=widths[column],
                minwidth=60
            )

        vertical_scroll = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        horizontal_scroll = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.tree.xview
        )

        self.tree.configure(
            yscrollcommand=vertical_scroll.set,
            xscrollcommand=horizontal_scroll.set
        )

        self.tree.grid(row=0, column=0, sticky="nsew")
        vertical_scroll.grid(row=0, column=1, sticky="ns")
        horizontal_scroll.grid(row=1, column=0, sticky="ew")

        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        bottom = ttk.Frame(main)
        bottom.pack(fill="x")

        self.count_label = ttk.Label(
            bottom,
            text="Records: 0"
        )
        self.count_label.pack(side="left")

        ttk.Button(
            bottom,
            text="Refresh Audit Logs",
            command=self.load_logs
        ).pack(side="right")

    def load_logs(self):
        try:
            self.all_logs = get_audit_logs(1000)

            actions = sorted({
                str(log[2])
                for log in self.all_logs
                if log[2] is not None
            })

            self.action_box["values"] = ["All Actions"] + actions

            if self.action_var.get() not in self.action_box["values"]:
                self.action_var.set("All Actions")

            self.apply_filters()

        except Exception as error:
            messagebox.showerror(
                "Audit Log Error",
                str(error),
                parent=self.window
            )

    def apply_filters(self):
        username = self.username_var.get().strip().lower()
        action = self.action_var.get()
        selected_date = self.date_var.get().strip()

        if selected_date:
            try:
                from datetime import datetime
                datetime.strptime(selected_date, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror(
                    "Invalid Date",
                    "Enter the date in YYYY-MM-DD format.",
                    parent=self.window
                )
                return

        for item in self.tree.get_children():
            self.tree.delete(item)

        filtered = []

        for log in self.all_logs:
            log_username = str(log[1] or "").lower()
            log_action = str(log[2] or "")
            log_date = str(log[6] or "")[:10]

            if username and username not in log_username:
                continue

            if action and action != "All Actions" and action != log_action:
                continue

            if selected_date and selected_date != log_date:
                continue

            filtered.append(log)

        for log in filtered:
            self.tree.insert(
                "",
                "end",
                values=tuple(
                    "-" if value is None else value
                    for value in log
                )
            )

        self.count_label.config(
            text=f"Records: {len(filtered)}"
        )

        if not filtered:
            self.tree.insert(
                "",
                "end",
                values=("-", "-", "-", "-", "-", "No matching records found", "-")
            )

    def clear_filters(self):
        self.username_var.set("")
        self.action_var.set("All Actions")
        self.date_var.set("")

        # Reload the latest records and display them without filters.
        self.load_logs()

        self.username_entry.focus_set()
