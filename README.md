# Zephra Account Tool

Account management CLI for tracking accounts, payment terms, and sending statements.

## Installation

```bash
pip install -e .
```

## Usage

### Accounts

```bash
zephra account add --name "Acme Corp" --contact-name "John" --email "john@acme.com"
zephra account list
zephra account show 1
zephra account update 1 --email "new@acme.com"
zephra account delete 1
```

### Payment Terms

```bash
zephra terms set 1 --net-days 30 --method bank_transfer --notes "Preferred client"
zephra terms show 1
```

### Transactions

```bash
zephra transaction add 1 --description "Invoice #1001" --amount 5000.00
zephra transaction add 1 --description "Payment received" --amount -2000.00
zephra transaction list 1
zephra transaction list 1 --since 2025-01-01
```

### Statements

```bash
zephra statement generate 1                    # Text output
zephra statement generate 1 --format pdf       # PDF file
zephra statement generate 1 --format pdf -o invoice.pdf
zephra statement send 1                        # Email text statement
zephra statement send 1 --format pdf           # Email with PDF attachment
```

## Email Configuration

Copy `.env.example` to `.env` and fill in your SMTP credentials:

```bash
cp .env.example .env
```

## Data Storage

Data is stored in `~/.zephra/zephra.db` (SQLite). Override with `ZEPHRA_DB_PATH` environment variable.
