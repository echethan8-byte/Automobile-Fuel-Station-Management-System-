
import tkinter as tk
from tkinter import ttk, messagebox

from backend.services.auth_service import verify_user


class LoginWindow:
    def __init__(self, root, on_success):
        self.root = root
        self.on_success = on_success

        # Use the main application window for login.
        self.root.title("Automobile Fuel Station - Login")
        self.root.geometry("420x320")
        self.root.resizable(False, False)

        self.create_widgets()
        self.username_entry.focus_set()

        self.root.protocol("WM_DELETE_WINDOW", self.close_window)

    def create_widgets(self):
        self.main_frame = ttk.Frame(self.root, padding=30)
        self.main_frame.pack(fill="both", expand=True)

        ttk.Label(
            self.main_frame,
            text="AUTOMOBILE FUEL STATION",
            font=("Arial", 16, "bold")
        ).pack(pady=(10, 8))

        ttk.Label(
            self.main_frame,
            text="Administrator / Staff Login"
        ).pack(pady=(0, 20))

        ttk.Label(self.main_frame, text="Username").pack(anchor="w")

        self.username_entry = ttk.Entry(self.main_frame)
        self.username_entry.pack(fill="x", pady=(5, 12))

        ttk.Label(self.main_frame, text="Password").pack(anchor="w")

        self.password_entry = ttk.Entry(
            self.main_frame,
            show="*"
        )
        self.password_entry.pack(fill="x", pady=(5, 18))

        ttk.Button(
            self.main_frame,
            text="Login",
            command=self.login
        ).pack(fill="x")

        self.root.bind("<Return>", lambda event: self.login())

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showwarning(
                "Missing Details",
                "Please enter username and password.",
                parent=self.root
            )
            return

        try:
            user = verify_user(username, password)
        except Exception as error:
            messagebox.showerror(
                "Login Error",
                str(error),
                parent=self.root
            )
            return

        if user is None:
            messagebox.showerror(
                "Login Failed",
                "Invalid username or password.",
                parent=self.root
            )
            self.password_entry.delete(0, tk.END)
            self.password_entry.focus_set()
            return

        self.root.unbind("<Return>")
        for widget in self.root.winfo_children():
            widget.destroy()

        self.on_success(user)

    def close_window(self):
        self.root.destroy()

