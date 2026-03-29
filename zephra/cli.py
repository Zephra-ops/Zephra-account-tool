import os
import tempfile

import click

from zephra.db import get_connection, init_db
from zephra import models
from zephra.statements import generate_text_statement


class Context:
    def __init__(self):
        self.conn = get_connection()
        init_db(self.conn)


pass_ctx = click.make_pass_decorator(Context, ensure=True)


@click.group()
@click.pass_context
def cli(ctx):
    """Zephra Account Management Tool"""
    ctx.ensure_object(Context)


# ── Account commands ──────────────────────────────────────


@cli.group()
def account():
    """Manage accounts"""


@account.command("add")
@click.option("--name", required=True, help="Company name")
@click.option("--contact-name", default=None, help="Contact person name")
@click.option("--email", default=None, help="Contact email")
@click.option("--phone", default=None, help="Contact phone")
@pass_ctx
def account_add(ctx, name, contact_name, email, phone):
    """Add a new account"""
    account_id = models.add_account(ctx.conn, name, contact_name, email, phone)
    click.echo(f"Account created: #{account_id} - {name}")


@account.command("list")
@pass_ctx
def account_list(ctx):
    """List all accounts"""
    accounts = models.list_accounts(ctx.conn)
    if not accounts:
        click.echo("No accounts found.")
        return
    click.echo(f"{'ID':<6} {'Company':<30} {'Balance':>12}")
    click.echo("-" * 50)
    for a in accounts:
        click.echo(f"{a['id']:<6} {a['company_name']:<30} ${a['balance']:>10,.2f}")


@account.command("show")
@click.argument("account_id", type=int)
@pass_ctx
def account_show(ctx, account_id):
    """Show account details"""
    a = models.get_account(ctx.conn, account_id)
    if not a:
        click.echo(f"Account #{account_id} not found.")
        return
    click.echo(f"Account #{a['id']}")
    click.echo(f"  Company:  {a['company_name']}")
    click.echo(f"  Contact:  {a['contact_name'] or '-'}")
    click.echo(f"  Email:    {a['contact_email'] or '-'}")
    click.echo(f"  Phone:    {a['contact_phone'] or '-'}")
    click.echo(f"  Balance:  ${a['balance']:,.2f}")

    terms = models.get_payment_terms(ctx.conn, account_id)
    if terms:
        click.echo(f"  Terms:    Net {terms['net_days']} days ({terms['payment_method'].replace('_', ' ').title()})")


@account.command("update")
@click.argument("account_id", type=int)
@click.option("--name", default=None, help="Company name")
@click.option("--contact-name", default=None, help="Contact person name")
@click.option("--email", default=None, help="Contact email")
@click.option("--phone", default=None, help="Contact phone")
@pass_ctx
def account_update(ctx, account_id, name, contact_name, email, phone):
    """Update an account"""
    models.update_account(ctx.conn, account_id,
                          company_name=name, contact_name=contact_name,
                          contact_email=email, contact_phone=phone)
    click.echo(f"Account #{account_id} updated.")


@account.command("delete")
@click.argument("account_id", type=int)
@click.confirmation_option(prompt="Are you sure you want to delete this account?")
@pass_ctx
def account_delete(ctx, account_id):
    """Delete an account"""
    models.delete_account(ctx.conn, account_id)
    click.echo(f"Account #{account_id} deleted.")


# ── Payment terms commands ────────────────────────────────


@cli.group()
def terms():
    """Manage payment terms"""


@terms.command("set")
@click.argument("account_id", type=int)
@click.option("--net-days", default=30, type=int, help="Net payment days (default: 30)")
@click.option("--method", default="bank_transfer", help="Payment method")
@click.option("--notes", default=None, help="Additional notes")
@pass_ctx
def terms_set(ctx, account_id, net_days, method, notes):
    """Set payment terms for an account"""
    a = models.get_account(ctx.conn, account_id)
    if not a:
        click.echo(f"Account #{account_id} not found.")
        return
    models.set_payment_terms(ctx.conn, account_id, net_days, method, notes)
    click.echo(f"Payment terms set for {a['company_name']}: Net {net_days} days, {method}")


@terms.command("show")
@click.argument("account_id", type=int)
@pass_ctx
def terms_show(ctx, account_id):
    """Show payment terms for an account"""
    terms = models.get_payment_terms(ctx.conn, account_id)
    if not terms:
        click.echo(f"No payment terms set for account #{account_id}.")
        return
    click.echo(f"Account #{account_id} Payment Terms:")
    click.echo(f"  Net Days:       {terms['net_days']}")
    click.echo(f"  Method:         {terms['payment_method'].replace('_', ' ').title()}")
    click.echo(f"  Notes:          {terms['notes'] or '-'}")


# ── Transaction commands ──────────────────────────────────


@cli.group()
def transaction():
    """Manage transactions"""


@transaction.command("add")
@click.argument("account_id", type=int)
@click.option("--description", "-d", required=True, help="Transaction description")
@click.option("--amount", "-a", required=True, type=float, help="Amount (positive=charge, negative=payment)")
@click.option("--date", default=None, help="Transaction date (YYYY-MM-DD, default: today)")
@pass_ctx
def transaction_add(ctx, account_id, description, amount, date):
    """Add a transaction to an account"""
    a = models.get_account(ctx.conn, account_id)
    if not a:
        click.echo(f"Account #{account_id} not found.")
        return
    models.add_transaction(ctx.conn, account_id, description, amount, date)
    click.echo(f"Transaction added: {description} ${amount:,.2f} -> {a['company_name']}")


@transaction.command("list")
@click.argument("account_id", type=int)
@click.option("--since", default=None, help="Filter transactions from date (YYYY-MM-DD)")
@pass_ctx
def transaction_list(ctx, account_id, since):
    """List transactions for an account"""
    txns = models.list_transactions(ctx.conn, account_id, since)
    if not txns:
        click.echo("No transactions found.")
        return
    click.echo(f"{'Date':<12} {'Description':<30} {'Amount':>12}")
    click.echo("-" * 56)
    for t in txns:
        click.echo(f"{t['date']:<12} {t['description']:<30} ${t['amount']:>10,.2f}")


# ── Statement commands ────────────────────────────────────


@cli.group()
def statement():
    """Generate and send statements"""


@statement.command("generate")
@click.argument("account_id", type=int)
@click.option("--format", "fmt", type=click.Choice(["text", "pdf"]), default="text", help="Output format")
@click.option("--output", "-o", default=None, help="Output file path (PDF only)")
@pass_ctx
def statement_generate(ctx, account_id, fmt, output):
    """Generate an account statement"""
    a = models.get_account(ctx.conn, account_id)
    if not a:
        click.echo(f"Account #{account_id} not found.")
        return

    terms = models.get_payment_terms(ctx.conn, account_id)
    txns = models.list_transactions(ctx.conn, account_id)

    if fmt == "text":
        click.echo(generate_text_statement(a, terms, txns))
    else:
        try:
            from zephra.statements import generate_pdf_statement
        except ImportError:
            click.echo("PDF generation requires reportlab: pip install reportlab")
            return
        output = output or f"statement_account_{account_id}.pdf"
        generate_pdf_statement(a, terms, txns, output)
        click.echo(f"PDF statement saved to: {output}")


@statement.command("send")
@click.argument("account_id", type=int)
@click.option("--format", "fmt", type=click.Choice(["text", "pdf"]), default="text", help="Statement format")
@pass_ctx
def statement_send(ctx, account_id, fmt):
    """Send a statement via email"""
    a = models.get_account(ctx.conn, account_id)
    if not a:
        click.echo(f"Account #{account_id} not found.")
        return
    if not a["contact_email"]:
        click.echo(f"No email address for account #{account_id}. Use 'account update' to set one.")
        return

    terms = models.get_payment_terms(ctx.conn, account_id)
    txns = models.list_transactions(ctx.conn, account_id)
    text = generate_text_statement(a, terms, txns)

    from zephra.email_sender import send_statement

    subject = f"Account Statement - {a['company_name']}"
    attachment = None

    if fmt == "pdf":
        try:
            from zephra.statements import generate_pdf_statement
        except ImportError:
            click.echo("PDF generation requires reportlab: pip install reportlab")
            return
        attachment = os.path.join(tempfile.gettempdir(), f"statement_{account_id}.pdf")
        generate_pdf_statement(a, terms, txns, attachment)

    send_statement(a["contact_email"], subject, text, attachment)
    click.echo(f"Statement sent to {a['contact_email']}")
