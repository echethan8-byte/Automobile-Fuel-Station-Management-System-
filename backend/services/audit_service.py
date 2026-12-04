
from backend.database.db import get_connection


def record_audit(user, action, entity_type, details, entity_id=None):
    if not user:
        raise ValueError("Logged-in user information is required.")

    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO audit_logs (
                user_id,
                username,
                action,
                entity_type,
                entity_id,
                details
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                user["user_id"],
                user["username"],
                action,
                entity_type,
                entity_id,
                details
            )
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_audit_logs(limit=500):
    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT
                log_id,
                username,
                action,
                entity_type,
                entity_id,
                details,
                created_at
            FROM audit_logs
            ORDER BY log_id DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()

        return rows

    finally:
        connection.close()
