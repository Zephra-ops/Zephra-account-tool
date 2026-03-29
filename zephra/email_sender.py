import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication

from dotenv import load_dotenv


def load_smtp_config():
    load_dotenv()
    required = ["SMTP_HOST", "SMTP_PORT", "SMTP_USER", "SMTP_PASSWORD", "SMTP_FROM"]
    config = {}
    missing = []
    for key in required:
        val = os.environ.get(key)
        if not val:
            missing.append(key)
        config[key] = val
    if missing:
        raise RuntimeError(f"Missing SMTP config: {', '.join(missing)}. Set them in .env or environment.")
    config["SMTP_PORT"] = int(config["SMTP_PORT"])
    return config


def send_statement(recipient_email, subject, body_text, attachment_path=None):
    config = load_smtp_config()

    msg = MIMEMultipart()
    msg["From"] = config["SMTP_FROM"]
    msg["To"] = recipient_email
    msg["Subject"] = subject

    msg.attach(MIMEText(body_text, "plain"))

    if attachment_path:
        with open(attachment_path, "rb") as f:
            part = MIMEApplication(f.read(), Name=os.path.basename(attachment_path))
        part["Content-Disposition"] = f'attachment; filename="{os.path.basename(attachment_path)}"'
        msg.attach(part)

    port = config["SMTP_PORT"]
    if port == 465:
        server = smtplib.SMTP_SSL(config["SMTP_HOST"], port)
    else:
        server = smtplib.SMTP(config["SMTP_HOST"], port)
        server.starttls()

    server.login(config["SMTP_USER"], config["SMTP_PASSWORD"])
    server.send_message(msg)
    server.quit()
