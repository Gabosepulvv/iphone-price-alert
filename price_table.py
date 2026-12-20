"""Genera y envía por Telegram una tabla con el historial de precios de los productos."""
import html
import os
import sys

from main import load_history, format_clp
from notifier import send_telegram_message

NAME_WIDTH = 30
ROWS_PER_MESSAGE = 40


def _row(entry):
    name = entry["name"]
    if len(name) > NAME_WIDTH:
        name = name[: NAME_WIDTH - 1] + "…"
    actual = format_clp(entry["last_price"])
    minimo = format_clp(entry["min_price"])
    return f"{name:<{NAME_WIDTH}} {actual:>10} {minimo:>10}"


def build_table_messages(history):
    if not history:
        return []

    products = sorted(history.values(), key=lambda e: e["name"])
    header = f"{'Producto':<{NAME_WIDTH}} {'Actual':>10} {'Mínimo':>10}"
    separator = "-" * len(header)

    chunks = [products[i : i + ROWS_PER_MESSAGE] for i in range(0, len(products), ROWS_PER_MESSAGE)]
    messages = []
    for idx, chunk in enumerate(chunks):
        title = "<b>📊 Historial de precios</b>"
        if len(chunks) > 1:
            title += f" ({idx + 1}/{len(chunks)})"
        rows = "\n".join(html.escape(_row(entry)) for entry in chunk)
        body = f"{title}\n\n<pre>{html.escape(header)}\n{html.escape(separator)}\n{rows}</pre>"
        messages.append(body)
    return messages


def main():
    dry_run = "--dry-run" in sys.argv
    history = load_history()
    messages = build_table_messages(history)

    if not messages:
        print("No hay productos en el historial todavía.")
        return

    for message in messages:
        print("\n--- Mensaje ---\n" + message)
        if not dry_run:
            token = os.environ["TELEGRAM_BOT_TOKEN"]
            chat_id = os.environ["TELEGRAM_CHAT_ID"]
            send_telegram_message(token, chat_id, message)

    if not dry_run:
        print(f"\n{len(messages)} mensaje(s) de tabla enviados a Telegram.")
    else:
        print("\n(dry-run: no se envió nada a Telegram)")


if __name__ == "__main__":
    main()
