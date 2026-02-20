import asyncio
from aiogram import Bot
from app.config import settings


async def send_order_to_telegram(message: str) -> bool:
    if not settings.telegram_bot_token or not settings.telegram_chat_id:
        return False
    try:
        bot = Bot(token=settings.telegram_bot_token)
        await bot.send_message(chat_id=settings.telegram_chat_id, text=message)
        await bot.session.close()
        return True
    except Exception:
        return False


def format_order_message(name: str, team: str, phone: str, lines: list[str], comment: str | None) -> str:
    parts = [
        "🛒 Новый заказ",
        "",
        f"👤 Имя: {name}",
        f"👥 Команда: {team}",
        f"📱 Телефон: {phone}",
        "",
        "Товары:",
        *lines,
    ]
    if comment:
        parts.extend(["", f"Комментарий: {comment}"])
    return "\n".join(parts)
