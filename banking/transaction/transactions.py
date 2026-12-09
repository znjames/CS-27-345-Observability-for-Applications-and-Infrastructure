from datetime import datetime, timezone
from db_helper import get_db_connection
from transaction.publisher import publish_transaction
import mariadb

import logging

logger = logging.getLogger("banking")

def record_transaction(username, tx_type, amount):
    """Returns 'ok', 'insufficient_funds', 'not_found', or 'error'."""
    conn = get_db_connection()
    if not conn:
        logger.error("No Database Connection")
        return "error"
    cur = conn.cursor()
    try:
        
        cur.execute(
            "SELECT id, balance FROM users WHERE uname = ? FOR UPDATE",
            (username,),
        )
        row = cur.fetchone()
        if row is None:
            conn.rollback()
            logger.error(f"user not found: {username}")
            return "not_found"

        user_id, balance = row
        new_balance = balance + amount if tx_type == "deposit" else balance - amount

        if new_balance < 0:
            conn.rollback()
            logger.warning(f"{username} has insufficient funds: balance={balance}, transaction_amnt={amount}")
            return "insufficient_funds"

        cur.execute("UPDATE users SET balance = ? WHERE id = ?", (new_balance, user_id))
        cur.execute(
            "INSERT INTO transactions (user_id, type, amount, balance_after) "
            "VALUES (?, ?, ?, ?)",
            (user_id, tx_type, amount, new_balance),
        )
        tx_id = cur.lastrowid
        conn.commit()

        # Publish to Kafka only if the commit succeeds
        publish_transaction({
            "transaction_id": tx_id,
            "user_id": user_id,
            "username": username,
            "type": tx_type,
            "amount": str(amount),
            "balance_after": str(new_balance),
            "created_at": datetime.now(timezone.utc).isoformat(),
        })
        return "ok"
    except mariadb.Error as e:
        logger.error(f"Transaction error: {e}")
        conn.rollback()
        return "error"
    finally:
        cur.close()
        conn.close()


def get_transaction_history(username, limit=50):
    conn = get_db_connection()
    if not conn:
        return []
    cur = conn.cursor()
    try:
        cur.execute(
            "SELECT t.type, t.amount, t.balance_after, t.created_at "
            "FROM transactions t JOIN users u ON u.id = t.user_id "
            "WHERE u.uname = ? "
            "ORDER BY t.created_at DESC, t.id DESC LIMIT ?",
            (username, limit),
        )
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()