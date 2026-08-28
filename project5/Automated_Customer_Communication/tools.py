from datetime import datetime


def get_current_date():
    return datetime.now().strftime("%Y-%m-%d")


def validate_email(email: str):
    if "@" in email and "." in email:
        return "Valid email address"
    return "Invalid email address"


def prepare_notification(message: str, recipient: str):
    return f"""
Notification prepared successfully.

Recipient: {recipient}
Message: {message}
Status: Ready to send
"""