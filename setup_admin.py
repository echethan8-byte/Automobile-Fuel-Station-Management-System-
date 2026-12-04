
from getpass import getpass

from backend.services.auth_service import create_user
from backend.database.db import get_connection


def main():
    connection = get_connection()

    try:
        count = connection.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]
    finally:
        connection.close()

    if count > 0:
        print("An account already exists. Administrator setup is not needed.")
        return

    print("=== Fuel Station Administrator Setup ===")

    username = input("Enter administrator username: ").strip()

    password = getpass("Enter administrator password: ")
    confirm_password = getpass("Confirm administrator password: ")

    if password != confirm_password:
        print("Passwords do not match. Please try again.")
        return

    try:
        create_user(username, password, "ADMIN")
        print("\nAdministrator account created successfully!")

    except ValueError as error:
        print(f"\nError: {error}")

    except Exception as error:
        print(f"\nCould not create account: {error}")


if __name__ == "__main__":
    main()
