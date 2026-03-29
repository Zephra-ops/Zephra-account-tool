import pytest
from zephra.db import get_connection, init_db
from zephra import models


@pytest.fixture
def conn():
    c = get_connection(":memory:")
    init_db(c)
    yield c
    c.close()


def test_add_and_get_account(conn):
    aid = models.add_account(conn, "Acme Corp", "John", "john@acme.com", "555-1234")
    a = models.get_account(conn, aid)
    assert a["company_name"] == "Acme Corp"
    assert a["contact_email"] == "john@acme.com"
    assert a["balance"] == 0.0


def test_list_accounts(conn):
    models.add_account(conn, "Beta Inc")
    models.add_account(conn, "Alpha LLC")
    accts = models.list_accounts(conn)
    assert len(accts) == 2
    assert accts[0]["company_name"] == "Alpha LLC"  # sorted


def test_update_account(conn):
    aid = models.add_account(conn, "Old Name")
    models.update_account(conn, aid, company_name="New Name")
    a = models.get_account(conn, aid)
    assert a["company_name"] == "New Name"


def test_delete_account(conn):
    aid = models.add_account(conn, "Gone Corp")
    models.delete_account(conn, aid)
    assert models.get_account(conn, aid) is None


def test_payment_terms_upsert(conn):
    aid = models.add_account(conn, "Terms Corp")
    models.set_payment_terms(conn, aid, net_days=45, payment_method="credit_card", notes="VIP")
    t = models.get_payment_terms(conn, aid)
    assert t["net_days"] == 45
    assert t["payment_method"] == "credit_card"

    models.set_payment_terms(conn, aid, net_days=60)
    t = models.get_payment_terms(conn, aid)
    assert t["net_days"] == 60


def test_transactions_and_balance(conn):
    aid = models.add_account(conn, "Txn Corp")
    models.add_transaction(conn, aid, "Invoice #1", 1000.00, "2025-01-15")
    models.add_transaction(conn, aid, "Payment received", -500.00, "2025-02-01")

    a = models.get_account(conn, aid)
    assert a["balance"] == 500.00

    txns = models.list_transactions(conn, aid)
    assert len(txns) == 2

    txns_filtered = models.list_transactions(conn, aid, since="2025-02-01")
    assert len(txns_filtered) == 1
    assert txns_filtered[0]["description"] == "Payment received"
