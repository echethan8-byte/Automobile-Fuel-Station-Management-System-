
from getpass import getpass
from backend.services.auth_service import create_user

username = input("Enter staff username: ").strip()
password = getpass("Enter staff password: ")
confirm = getpass("Confirm staff password: ")

if password != confirm:
    print("Passwords do not match.")
else:
    try:
        create_user(username, password, "STAFF")
        print("Staff account created successfully!")
    except Exception as error:
        print("Error:", error)
