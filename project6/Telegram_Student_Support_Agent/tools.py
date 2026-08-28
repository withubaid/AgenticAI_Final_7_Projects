from datetime import datetime


def get_date():
    return datetime.now().strftime("%Y-%m-%d")


def calculate(expression: str):
    try:
        return str(eval(expression, {"__builtins__": {}}))
    except Exception as e:
        return f"Calculation error: {e}"


def text_summary(text: str):
    words = text.split()

    return (
        f"Words: {len(words)}\n"
        f"Characters: {len(text)}"
    )