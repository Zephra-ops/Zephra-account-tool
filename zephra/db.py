import os
import sqlite3


def get_db_path():
    path = os.environ.get("ZEPHRA_DB_PATH")
    if path:
        return path
    db_dir = os.path.join(os.path.expanduser("~"), ".zephra")
    os.makedirs(db_dir, exist_ok=True)
    return os.path.join(db_dir, "zephra.db")


def get_connection(db_path=None):
    path = db_path or get_db_path()
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(conn):
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS accounts (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            company_name  TEXT NOT NULL UNIQUE,
            contact_name  TEXT,
            contact_email TEXT,
            contact_phone TEXT,
            balance       REAL NOT NULL DEFAULT 0.0,
            created_at    TEXT NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS payment_terms (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            account_id     INTEGER NOT NULL UNIQUE REFERENCES accounts(id) ON DELETE CASCADE,
            net_days       INTEGER NOT NULL DEFAULT 30,
            payment_method TEXT NOT NULL DEFAULT 'bank_transfer',
            notes          TEXT
        );

        CREATE TABLE IF NOT EXISTS transactions (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            account_id  INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
            date        TEXT NOT NULL DEFAULT (date('now')),
            description TEXT NOT NULL,
            amount      REAL NOT NULL,
            created_at  TEXT NOT NULL DEFAULT (datetime('now'))
        );
    """)
