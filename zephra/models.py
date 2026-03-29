from datetime import date


def add_account(conn, company_name, contact_name=None, contact_email=None, contact_phone=None):
    cur = conn.execute(
        "INSERT INTO accounts (company_name, contact_name, contact_email, contact_phone) VALUES (?, ?, ?, ?)",
        (company_name, contact_name, contact_email, contact_phone),
    )
    conn.commit()
    return cur.lastrowid


def get_account(conn, account_id):
    return conn.execute("SELECT * FROM accounts WHERE id = ?", (account_id,)).fetchone()


def get_account_by_name(conn, name):
    return conn.execute("SELECT * FROM accounts WHERE company_name = ?", (name,)).fetchone()


def list_accounts(conn):
    return conn.execute("SELECT * FROM accounts ORDER BY company_name").fetchall()


def update_account(conn, account_id, **fields):
    allowed = {"company_name", "contact_name", "contact_email", "contact_phone"}
    updates = {k: v for k, v in fields.items() if k in allowed and v is not None}
    if not updates:
        return
    set_clause = ", ".join(f"{k} = ?" for k in updates)
    values = list(updates.values()) + [account_id]
    conn.execute(f"UPDATE accounts SET {set_clause} WHERE id = ?", values)
    conn.commit()


def delete_account(conn, account_id):
    conn.execute("DELETE FROM accounts WHERE id = ?", (account_id,))
    conn.commit()


def set_payment_terms(conn, account_id, net_days=30, payment_method="bank_transfer", notes=None):
    conn.execute(
        """INSERT INTO payment_terms (account_id, net_days, payment_method, notes)
           VALUES (?, ?, ?, ?)
           ON CONFLICT(account_id) DO UPDATE SET
               net_days = excluded.net_days,
               payment_method = excluded.payment_method,
               notes = excluded.notes""",
        (account_id, net_days, payment_method, notes),
    )
    conn.commit()


def get_payment_terms(conn, account_id):
    return conn.execute("SELECT * FROM payment_terms WHERE account_id = ?", (account_id,)).fetchone()


def add_transaction(conn, account_id, description, amount, txn_date=None):
    txn_date = txn_date or date.today().isoformat()
    conn.execute(
        "INSERT INTO transactions (account_id, date, description, amount) VALUES (?, ?, ?, ?)",
        (account_id, txn_date, description, amount),
    )
    conn.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (amount, account_id))
    conn.commit()


def list_transactions(conn, account_id, since=None):
    if since:
        return conn.execute(
            "SELECT * FROM transactions WHERE account_id = ? AND date >= ? ORDER BY date, id",
            (account_id, since),
        ).fetchall()
    return conn.execute(
        "SELECT * FROM transactions WHERE account_id = ? ORDER BY date, id",
        (account_id,),
    ).fetchall()
