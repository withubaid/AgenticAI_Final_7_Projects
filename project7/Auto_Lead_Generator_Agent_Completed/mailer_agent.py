import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from dotenv import load_dotenv

load_dotenv()

SENDER_EMAIL = os.getenv("SENDER_EMAIL", "").strip()
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD", "").strip()


def email_configured() -> bool:
    return bool(
        SENDER_EMAIL
        and SENDER_PASSWORD
        and "@" in SENDER_EMAIL
        and SENDER_PASSWORD.lower() not in {"available", "your_password_here"}
    )


def send_email(to_email: str, subject: str, body: str) -> tuple[bool, str]:
    if not to_email or "@" not in to_email:
        return False, "Invalid email"

    if not email_configured():
        return False, "Sender email configuration missing"

    message = MIMEMultipart()
    message["From"] = SENDER_EMAIL
    message["To"] = to_email
    message["Subject"] = subject
    message.attach(MIMEText(body, "plain", "utf-8"))

    try:
        with smtplib.SMTP("smtp.gmail.com", 587, timeout=20) as server:
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(message)

        return True, "Email Sent"
    except Exception as exc:
        return False, str(exc)
