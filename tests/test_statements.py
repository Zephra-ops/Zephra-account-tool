import os
import tempfile
import pytest
from zephra.db import get_connection, init_db
from zephra import models
from zephra.statements import generate_text_statement, generate_pdf_statement


@pytest.fixture
def sample_data():
    conn = get_connection(":memory:")
    init_db(conn)
    aid = models.add_account(conn, "Test Corp", "Jane Doe", "jane@test.com", "555-0000")
    models.set_payment_terms(conn, aid, net_days=30, payment_method="bank_transfer")
    models.add_transaction(conn, aid, "Consulting services", 5000.00, "2025-03-01")
    models.add_transaction(conn, aid, "Payment - thank you", -2000.00, "2025-03-15")

    account = models.get_account(conn, aid)
    terms = models.get_payment_terms(conn, aid)
    txns = models.list_transactions(conn, aid)
    yield account, terms, txns
    conn.close()


def test_text_statement(sample_data):
    account, terms, txns = sample_data
    text = generate_text_statement(account, terms, txns)
    assert "Test Corp" in text
    assert "Consulting services" in text
    assert "Net 30 days" in text
    assert "3,000.00" in text  # balance


def test_pdf_statement(sample_data):
    account, terms, txns = sample_data
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
        path = f.name
    try:
        generate_pdf_statement(account, terms, txns, path)
        assert os.path.exists(path)
        assert os.path.getsize(path) > 0
    finally:
        os.unlink(path)
