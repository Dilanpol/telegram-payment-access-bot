import sqlite3

connection = sqlite3.connect(
    "app.db",
    check_same_thread=False
)

cursor = connection.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS payments (
    email TEXT PRIMARY KEY,
    telegram_id INTEGER,
    is_paid INTEGER DEFAULT 0
)
""")

connection.commit()


def save_payment(email: str, telegram_id: int):

    cursor.execute(
        """
        INSERT OR REPLACE INTO payments (
            email,
            telegram_id
        )
        VALUES (?, ?)
        """,
        (email, telegram_id)
    )

    connection.commit()


def get_telegram_id(email: str):

    cursor.execute(
        """
        SELECT telegram_id
        FROM payments
        WHERE email = ?
        """,
        (email,)
    )

    result = cursor.fetchone()

    if result:

        return result[0]

    return None


def mark_as_paid(email: str):

    cursor.execute(
        """
        UPDATE payments
        SET is_paid = 1
        WHERE email = ?
        """,
        (email,)
    )

    connection.commit()


def is_payment_completed(email: str):

    cursor.execute(
        """
        SELECT is_paid
        FROM payments
        WHERE email = ?
        """,
        (email,)
    )

    result = cursor.fetchone()

    if result:

        return result[0] == 1

    return False