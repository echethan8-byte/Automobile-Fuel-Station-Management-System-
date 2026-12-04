
import hashlib
import hmac
import secrets

from backend.database.db import get_connection


ITERATIONS = 600000


def hash_password(password):
    salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        ITERATIONS
    )

    return (
        f"pbkdf2_sha256${ITERATIONS}$"
        f"{salt.hex()}${password_hash.hex()}"
    )


def verify_password(password, stored_hash):
    try:
        algorithm, iterations, salt_hex, hash_hex = stored_hash.split("$")

        if algorithm != "pbkdf2_sha256":
            return False

        actual_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt_hex),
            int(iterations)
        )

        return hmac.compare_digest(
            actual_hash,
            bytes.fromhex(hash_hex)
        )

    except (ValueError, TypeError):
        return False


def create_user(username, password, role="ADMIN"):
    username = username.strip()

    if not username:
        raise ValueError("Username cannot be empty.")

    if len(password) < 8:
        raise ValueError("Password must contain at least 8 characters.")

    if role not in ("ADMIN", "STAFF"):
        raise ValueError("Invalid user role.")

    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO users (username, password_hash, role, is_active)
            VALUES (?, ?, ?, 1)
            """,
            (username, hash_password(password), role)
        )
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def verify_user(username, password):
    connection = get_connection()

    try:
        user = connection.execute(
            """
            SELECT user_id, username, password_hash, role
            FROM users
            WHERE username = ? AND is_active = 1
            """,
            (username.strip(),)
        ).fetchone()

        if user is None:
            return None

        if verify_password(password, user[2]):
            return {
                "user_id": user[0],
                "username": user[1],
                "role": user[3]
            }

        return None

    finally:
        connection.close()


def change_user_password(user_id, new_password):
    if len(new_password) < 8:
        raise ValueError("Password must contain at least 8 characters.")

    connection = get_connection()

    try:
        result = connection.execute(
            """
            UPDATE users
            SET password_hash = ?
            WHERE user_id = ? AND is_active = 1
            """,
            (hash_password(new_password), user_id)
        )

        if result.rowcount == 0:
            raise ValueError("Active user account was not found.")

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def change_user_role(user_id, new_role):
    if new_role not in ("ADMIN", "STAFF"):
        raise ValueError("Invalid user role.")

    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        user = connection.execute(
            """
            SELECT role, is_active
            FROM users
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchone()

        if user is None:
            raise ValueError("User account not found.")

        old_role, is_active = user

        if old_role == "ADMIN" and new_role == "STAFF" and is_active:
            admin_count = connection.execute(
                """
                SELECT COUNT(*)
                FROM users
                WHERE role = 'ADMIN' AND is_active = 1
                """
            ).fetchone()[0]

            if admin_count <= 1:
                raise ValueError(
                    "Cannot change the role of the last active administrator."
                )

        connection.execute(
            "UPDATE users SET role = ? WHERE user_id = ?",
            (new_role, user_id)
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def deactivate_user(user_id, current_user_id):
    if user_id == current_user_id:
        raise ValueError("You cannot deactivate your own account.")

    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        user = connection.execute(
            """
            SELECT role, is_active
            FROM users
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchone()

        if user is None:
            raise ValueError("User account not found.")

        role, is_active = user

        if not is_active:
            raise ValueError("This account is already deactivated.")

        if role == "ADMIN":
            admin_count = connection.execute(
                """
                SELECT COUNT(*)
                FROM users
                WHERE role = 'ADMIN' AND is_active = 1
                """
            ).fetchone()[0]

            if admin_count <= 1:
                raise ValueError(
                    "Cannot deactivate the last active administrator."
                )

        connection.execute(
            "UPDATE users SET is_active = 0 WHERE user_id = ?",
            (user_id,)
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def reactivate_user(user_id):
    connection = get_connection()

    try:
        result = connection.execute(
            """
            UPDATE users
            SET is_active = 1
            WHERE user_id = ?
            """,
            (user_id,)
        )

        if result.rowcount == 0:
            raise ValueError("User account not found.")

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

