from datetime import datetime, timedelta


def generate_text_statement(account, terms, transactions):
    lines = []
    lines.append("=" * 60)
    lines.append("ACCOUNT STATEMENT")
    lines.append("=" * 60)
    lines.append("")
    lines.append(f"Company:  {account['company_name']}")
    if account["contact_name"]:
        lines.append(f"Contact:  {account['contact_name']}")
    if account["contact_email"]:
        lines.append(f"Email:    {account['contact_email']}")
    if account["contact_phone"]:
        lines.append(f"Phone:    {account['contact_phone']}")
    lines.append("")

    if terms:
        lines.append(f"Payment Terms:  Net {terms['net_days']} days")
        lines.append(f"Payment Method: {terms['payment_method'].replace('_', ' ').title()}")
        if terms["notes"]:
            lines.append(f"Notes:          {terms['notes']}")
        lines.append("")

    lines.append("-" * 60)
    lines.append(f"{'Date':<12} {'Description':<30} {'Amount':>14}")
    lines.append("-" * 60)

    for txn in transactions:
        amount_str = f"${txn['amount']:>12,.2f}"
        lines.append(f"{txn['date']:<12} {txn['description']:<30} {amount_str}")

    lines.append("-" * 60)
    lines.append(f"{'':42} {'Balance Due:':>0} ${account['balance']:>8,.2f}")

    if terms and transactions:
        last_date = max(txn["date"] for txn in transactions)
        due_date = datetime.strptime(last_date, "%Y-%m-%d") + timedelta(days=terms["net_days"])
        lines.append(f"{'':42} {'Due Date:':>0}    {due_date.strftime('%Y-%m-%d')}")

    lines.append("")
    lines.append(f"Statement generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    lines.append("=" * 60)

    return "\n".join(lines)


def generate_pdf_statement(account, terms, transactions, output_path):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet

    doc = SimpleDocTemplate(output_path, pagesize=letter,
                            topMargin=0.75 * inch, bottomMargin=0.75 * inch)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("Account Statement", styles["Title"]))
    elements.append(Spacer(1, 12))

    info_lines = [f"<b>Company:</b> {account['company_name']}"]
    if account["contact_name"]:
        info_lines.append(f"<b>Contact:</b> {account['contact_name']}")
    if account["contact_email"]:
        info_lines.append(f"<b>Email:</b> {account['contact_email']}")

    for line in info_lines:
        elements.append(Paragraph(line, styles["Normal"]))
    elements.append(Spacer(1, 12))

    if terms:
        elements.append(Paragraph(f"<b>Payment Terms:</b> Net {terms['net_days']} days | {terms['payment_method'].replace('_', ' ').title()}", styles["Normal"]))
        if terms["notes"]:
            elements.append(Paragraph(f"<b>Notes:</b> {terms['notes']}", styles["Normal"]))
        elements.append(Spacer(1, 12))

    table_data = [["Date", "Description", "Amount"]]
    for txn in transactions:
        table_data.append([txn["date"], txn["description"], f"${txn['amount']:,.2f}"])
    table_data.append(["", "Balance Due", f"${account['balance']:,.2f}"])

    table = Table(table_data, colWidths=[1.5 * inch, 3.5 * inch, 1.5 * inch])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2c3e50")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ALIGN", (2, 0), (2, -1), "RIGHT"),
        ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
        ("LINEBELOW", (0, 0), (-1, 0), 1, colors.black),
        ("LINEABOVE", (0, -1), (-1, -1), 1, colors.black),
        ("ROWBACKGROUNDS", (0, 1), (-1, -2), [colors.white, colors.HexColor("#ecf0f1")]),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 12))

    if terms and transactions:
        from datetime import datetime, timedelta
        last_date = max(txn["date"] for txn in transactions)
        due_date = datetime.strptime(last_date, "%Y-%m-%d") + timedelta(days=terms["net_days"])
        elements.append(Paragraph(f"<b>Due Date:</b> {due_date.strftime('%Y-%m-%d')}", styles["Normal"]))

    elements.append(Spacer(1, 6))
    elements.append(Paragraph(f"Statement generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles["Italic"]))

    doc.build(elements)
