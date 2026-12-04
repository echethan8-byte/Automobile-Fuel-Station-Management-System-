
import tkinter as tk
from tkinter import ttk, messagebox

from backend.services.stock_service import get_stock_transactions


class StockHistoryWindow:

    def __init__(self, root):
        self.root = root
        self.root.title("Fuel Stock Transaction History")
        self.root.geometry("950x500")

        title = ttk.Label(
            root,
            text="FUEL STOCK TRANSACTION HISTORY",
            font=("Arial", 19, "bold")
        )
        title.pack(pady=15)

        columns = (
            "id",
            "fuel",
            "type",
            "liters",
            "date",
            "supplier"
        )

        frame = ttk.Frame(root, padding=15)
        frame.pack(fill="both", expand=True)

        self.tree = ttk.Treeview(
            frame,
            columns=columns,
            show="headings"
        )

        headings = {
            "id": "Transaction ID",
            "fuel": "Fuel Type",
            "type": "Transaction Type",
            "liters": "Quantity (L)",
            "date": "Date",
            "supplier": "Supplier / Tanker"
        }

        widths = {
            "id": 100,
            "fuel": 110,
            "type": 140,
            "liters": 120,
            "date": 120,
            "supplier": 250
        }

        for column in columns:
            self.tree.heading(column, text=headings[column])
            self.tree.column(
                column,
                width=widths[column],
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        buttons = ttk.Frame(root, padding=10)
        buttons.pack()

        ttk.Button(
            buttons,
            text="Refresh History",
            command=self.load_history
        ).pack(side="left", padx=10)

        ttk.Button(
            buttons,
            text="Close",
            command=root.destroy
        ).pack(side="left", padx=10)

        self.load_history()

    def load_history(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            rows = get_stock_transactions()

            for row in rows:
                self.tree.insert(
                    "",
                    "end",
                    values=row
                )

            if not rows:
                messagebox.showinfo(
                    "Stock History",
                    "No stock transactions found."
                )

        except Exception as error:
            messagebox.showerror(
                "History Error",
                str(error)
            )


if __name__ == "__main__":
    root = tk.Tk()
    app = StockHistoryWindow(root)
    root.mainloop()
