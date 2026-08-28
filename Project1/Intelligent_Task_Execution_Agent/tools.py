from datetime import datetime


def calculate(expression: str) -> str:
    try:
        result = eval(expression, {"__builtins__": {}}, {})
        return str(result)
    except Exception as e:
        return f"Calculation error: {e}"


def get_current_date() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def text_analyzer(text: str) -> str:
    words = text.split()
    characters = len(text)

    return (
        f"Words: {len(words)}\n"
        f"Characters: {characters}"
    )