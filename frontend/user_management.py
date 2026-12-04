
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

from backend.database.db import get_connection
from backend.services.audit_service import record_audit
from backend.services.auth_service import (
    create_user,
    change_user_password,
    change_user_role,
    deactivate_user,
    reactivate_user
)


class UserManagementWindow:
    def __init__(self, root, current_user):
        self.root = root
        self.current_user = current_user

        self.window = tk.Toplevel(root)
        self.window.title("Administrator - User Management")
        self.window.geometry("950x650")
        self.window.minsize(800, 550)

        self.create_widgets()
        self.load_users()

    def write_audit(self, action, entity_type, details, entity_id=None):
        try:
            record_audit(
                self.current_user,
                action,
                entity_type,
                details,
                entity_id
            )
        except Exception as error:
            messagebox.showwarning(
                "Audit Logging Warning",
                "The operation succeeded, but its audit record could not "
                f"be saved.\n\nDetails: {error}",
                parent=self.window
            )

    def create_widgets(self):
        main = ttk.Frame(self.window, padding=15)
        main.pack(fill="both", expand=True)

        ttk.Label(
            main,
            text="USER MANAGEMENT",
            font=("Arial", 18, "bold")
        ).pack(pady=10)

        table_frame = ttk.LabelFrame(
            main,
            text="Registered Users",
            padding=10
        )
        table_frame.pack(fill="both", expand=True, pady=8)

        columns = (
            "user_id", "username", "role",
            "status", "created_at"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=12
        )

        headings = {
            "user_id": "User ID",
            "username": "Username",
            "role": "Role",
            "status": "Account Status",
            "created_at": "Created At"
        }

        widths = {
            "user_id": 70,
            "username": 160,
            "role": 100,
            "status": 130,
            "created_at": 190
        }

        for column in columns:
            self.tree.heading(column, text=headings[column])
            self.tree.column(column, width=widths[column])

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        ttk.Button(
            main,
            text="Refresh Users",
            command=self.load_users
        ).pack(anchor="e", pady=5)

        actions = ttk.LabelFrame(
            main,
            text="Manage Selected User",
            padding=10
        )
        actions.pack(fill="x", pady=8)

        ttk.Button(
            actions,
            text="Change Password",
            command=self.change_password
        ).pack(side="left", padx=5, pady=5)

        ttk.Button(
            actions,
            text="Change Role",
            command=self.change_role
        ).pack(side="left", padx=5, pady=5)

        ttk.Button(
            actions,
            text="Deactivate Account",
            command=self.deactivate
        ).pack(side="left", padx=5, pady=5)

        ttk.Button(
            actions,
            text="Reactivate Account",
            command=self.reactivate
        ).pack(side="left", padx=5, pady=5)

        form = ttk.LabelFrame(
            main,
            text="Create New User",
            padding=12
        )
        form.pack(fill="x", pady=8)

        ttk.Label(form, text="Username").grid(
            row=0, column=0, padx=8, pady=6, sticky="w"
        )

        self.username_entry = ttk.Entry(form, width=25)
        self.username_entry.grid(row=0, column=1, padx=8, pady=6)

        ttk.Label(form, text="Password").grid(
            row=1, column=0, padx=8, pady=6, sticky="w"
        )

        self.password_entry = ttk.Entry(
            form, width=25, show="*"
        )
        self.password_entry.grid(row=1, column=1, padx=8, pady=6)

        ttk.Label(form, text="Confirm Password").grid(
            row=2, column=0, padx=8, pady=6, sticky="w"
        )

        self.confirm_entry = ttk.Entry(
            form, width=25, show="*"
        )
        self.confirm_entry.grid(row=2, column=1, padx=8, pady=6)

        ttk.Label(form, text="User Role").grid(
            row=3, column=0, padx=8, pady=6, sticky="w"
        )

        self.role_box = ttk.Combobox(
            form,
            values=["STAFF", "ADMIN"],
            state="readonly",
            width=22
        )
        self.role_box.grid(row=3, column=1, padx=8, pady=6)
        self.role_box.set("STAFF")

        ttk.Button(
            form,
            text="Create User",
            command=self.create_new_user
        ).grid(row=4, column=0, columnspan=2, pady=10)

    def selected_user(self):
        selected = self.tree.selection()

        if not selected:
            messagebox.showwarning(
                "Select User",
                "Please select a user from the table.",
                parent=self.window
            )
            return None

        values = self.tree.item(selected[0], "values")

        return {
            "user_id": int(values[0]),
            "username": values[1],
            "role": values[2],
            "status": values[3]
        }

    def load_users(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        connection = get_connection()

        try:
            users = connection.execute(
                """
                SELECT user_id, username, role,
                       is_active, created_at
                FROM users
                ORDER BY user_id
                """
            ).fetchall()

            for user in users:
                status = "ACTIVE" if user[3] else "DEACTIVATED"

                self.tree.insert(
                    "",
                    "end",
                    values=(
                        user[0],
                        user[1],
                        user[2],
                        status,
                        user[4]
                    )
                )

        finally:
            connection.close()

    def create_new_user(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        confirm = self.confirm_entry.get()
        role = self.role_box.get()

        if not username or not password or not confirm:
            messagebox.showwarning(
                "Missing Information",
                "Please fill in all fields.",
                parent=self.window
            )
            return

        if password != confirm:
            messagebox.showerror(
                "Password Error",
                "Passwords do not match.",
                parent=self.window
            )
            return

        try:
            create_user(username, password, role)
            self.write_audit(
                "CREATE_USER", "USER",
                f"Created account '{username}' with role {role}."
            )

            messagebox.showinfo(
                "Success",
                f"{role} account created successfully!",
                parent=self.window
            )

            self.username_entry.delete(0, tk.END)
            self.password_entry.delete(0, tk.END)
            self.confirm_entry.delete(0, tk.END)
            self.role_box.set("STAFF")

            self.load_users()

        except Exception as error:
            messagebox.showerror(
                "Creation Error",
                str(error),
                parent=self.window
            )

    def change_password(self):
        user = self.selected_user()
        if user is None:
            return

        if user["status"] != "ACTIVE":
            messagebox.showwarning(
                "Inactive Account",
                "Reactivate this account before changing its password.",
                parent=self.window
            )
            return

        password = simpledialog.askstring(
            "Change Password",
            f"Enter a new password for {user['username']}:",
            show="*",
            parent=self.window
        )

        if password is None:
            return

        confirm = simpledialog.askstring(
            "Confirm Password",
            "Enter the new password again:",
            show="*",
            parent=self.window
        )

        if confirm is None:
            return

        if password != confirm:
            messagebox.showerror(
                "Password Error",
                "Passwords do not match.",
                parent=self.window
            )
            return

        try:
            change_user_password(user["user_id"], password)
            self.write_audit(
                "CHANGE_PASSWORD", "USER",
                f"Changed password for account '{user['username']}' .",
                user["user_id"]
            )

            messagebox.showinfo(
                "Success",
                "Password changed successfully.",
                parent=self.window
            )

        except Exception as error:
            messagebox.showerror(
                "Error",
                str(error),
                parent=self.window
            )

    def change_role(self):
        user = self.selected_user()
        if user is None:
            return

        new_role = simpledialog.askstring(
            "Change Role",
            f"Current role: {user['role']}\n"
            "Enter new role (ADMIN or STAFF):",
            parent=self.window
        )

        if new_role is None:
            return

        new_role = new_role.strip().upper()

        if new_role not in ("ADMIN", "STAFF"):
            messagebox.showerror(
                "Invalid Role",
                "Enter ADMIN or STAFF.",
                parent=self.window
            )
            return

        if not messagebox.askyesno(
            "Confirm Role Change",
            f"Change {user['username']} to {new_role}?",
            parent=self.window
        ):
            return

        try:
            change_user_role(user["user_id"], new_role)
            self.write_audit(
                "CHANGE_ROLE", "USER",
                f"Changed role for '{user['username']}' from {user['role']} to {new_role}.",
                user["user_id"]
            )

            messagebox.showinfo(
                "Success",
                "User role updated successfully.",
                parent=self.window
            )

            self.load_users()

        except Exception as error:
            messagebox.showerror(
                "Error",
                str(error),
                parent=self.window
            )

    def deactivate(self):
        user = self.selected_user()
        if user is None:
            return

        if user["user_id"] == self.current_user["user_id"]:
            messagebox.showwarning(
                "Not Allowed",
                "You cannot deactivate your own account.",
                parent=self.window
            )
            return

        if user["status"] == "DEACTIVATED":
            messagebox.showinfo(
                "Already Deactivated",
                "This account is already deactivated.",
                parent=self.window
            )
            return

        if not messagebox.askyesno(
            "Confirm Deactivation",
            f"Deactivate account '{user['username']}'?\n"
            "This user will no longer be able to log in.",
            parent=self.window
        ):
            return

        try:
            deactivate_user(
                user["user_id"],
                self.current_user["user_id"]
            )
            self.write_audit(
                "DEACTIVATE_USER", "USER",
                f"Deactivated account '{user['username']}'.",
                user["user_id"]
            )

            messagebox.showinfo(
                "Success",
                "Account deactivated successfully.",
                parent=self.window
            )

            self.load_users()

        except Exception as error:
            messagebox.showerror(
                "Error",
                str(error),
                parent=self.window
            )

    def reactivate(self):
        user = self.selected_user()
        if user is None:
            return

        if user["status"] == "ACTIVE":
            messagebox.showinfo(
                "Already Active",
                "This account is already active.",
                parent=self.window
            )
            return

        if not messagebox.askyesno(
            "Confirm Reactivation",
            f"Reactivate account '{user['username']}'?",
            parent=self.window
        ):
            return

        try:
            reactivate_user(user["user_id"])
            self.write_audit(
                "REACTIVATE_USER", "USER",
                f"Reactivated account '{user['username']}' .",
                user["user_id"]
            )

            messagebox.showinfo(
                "Success",
                "Account reactivated successfully.",
                parent=self.window
            )

            self.load_users()

        except Exception as error:
            messagebox.showerror(
                "Error",
                str(error),
                parent=self.window
            )

