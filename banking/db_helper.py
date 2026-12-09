from werkzeug.security import generate_password_hash
import mariadb
import os
import sys
import logging

logger = logging.getLogger(__name__)

# Returns a mariadb connection object using preconfigured connection parameters
def get_db_connection():
    try:
        conn = mariadb.connect(
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWD"),
            host=os.getenv("DB_HOST"),
            port=int(os.getenv("DB_PORT", 3306)),
            database=os.getenv("DB_NAME"),
        )
        return conn
    except mariadb.Error as e:
        logger.error(f"Error connecting to MariaDB: {e}")
        return None

# Initializes necessary tables if they don't exist
def init_db():
    conn = get_db_connection()
    if not conn:
        logger.error("Could not connect to database on startup.")
        sys.exit(1)

    cur = conn.cursor()

    try:
        # Create users table
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                uname VARCHAR(255) NOT NULL UNIQUE,
                balance DECIMAL(10,2) NOT NULL DEFAULT 1.23,
                passwd VARCHAR(255) NOT NULL
            )
        """
        )

        # Create transactions table
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS transactions (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                type ENUM('deposit', 'withdraw') NOT NULL,
                amount DECIMAL(10,2) NOT NULL,
                balance_after DECIMAL(10,2) NOT NULL,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                INDEX idx_user_created (user_id, created_at)
            )
        """
        )

        # Hash default admin password before saving
        admin_pass_hash = generate_password_hash("admin")

        # Insert default admin user if not already present
        cur.execute(
            "INSERT IGNORE INTO users (uname, passwd) VALUES (?, ?)",
            ("admin", admin_pass_hash),
        )
        conn.commit()
        logger.info("Database schema verified.")
    except mariadb.Error as e:
        logger.error(f"Error initializing database: {e}")
        conn.rollback()
    finally:
        cur.close()
        conn.close()