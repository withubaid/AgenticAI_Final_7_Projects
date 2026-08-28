import os
import requests

from dotenv import load_dotenv

from agent import run_agent


load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

if not BOT_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN is missing from .env")


BASE_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"


def send_message(chat_id, text):
    requests.post(
        f"{BASE_URL}/sendMessage",
        data={
            "chat_id": chat_id,
            "text": text
        },
        timeout=30
    )


def main():

    offset = None

    print("Telegram Agent is running...")

    while True:

        response = requests.get(
            f"{BASE_URL}/getUpdates",
            params={
                "timeout": 30,
                "offset": offset
            },
            timeout=35
        )

        data = response.json()

        for update in data.get("result", []):

            offset = update["update_id"] + 1

            message = update.get("message")

            if not message:
                continue

            chat_id = message["chat"]["id"]
            text = message.get("text", "")

            if not text:
                continue

            try:
                answer = run_agent(text)

                send_message(
                    chat_id,
                    answer
                )

            except Exception as e:

                send_message(
                    chat_id,
                    f"Error: {e}"
                )


if __name__ == "__main__":
    main()