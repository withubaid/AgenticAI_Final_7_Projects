def calculate(expression: str) -> str:
    try:
        return str(eval(expression, {"__builtins__": {}}, {}))
    except Exception as e:
        return f"Calculation error: {e}"


def analyze_text(text: str) -> str:
    words = text.split()

    return (
        f"Word count: {len(words)}\n"
        f"Character count: {len(text)}"
    )