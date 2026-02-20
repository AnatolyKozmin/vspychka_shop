import asyncio
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.database import init_db
from app.routers import products, orders, admin, settings, categories

UPLOADS_DIR = Path(__file__).resolve().parent.parent / "uploads"
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)


async def run_telegram_bot():
    """Фоновый бот: команда /get_chat_id — присылает ID чата для .env"""
    from app.config import settings
    if not settings.telegram_bot_token:
        return
    from aiogram import Bot, Dispatcher
    from aiogram.filters import Command
    from aiogram.types import Message

    async def cmd_get_chat_id(message: Message) -> None:
        chat_id = message.chat.id
        await message.answer(
            f"🆔 ID этого чата: `{chat_id}`\n\n"
            "Добавь в backend/.env: TELEGRAM_CHAT_ID=" + str(chat_id),
            parse_mode="Markdown",
        )

    bot = Bot(token=settings.telegram_bot_token)
    dp = Dispatcher()
    dp.message.register(cmd_get_chat_id, Command("get_chat_id"))
    try:
        await dp.start_polling(bot)
    except asyncio.CancelledError:
        await bot.session.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    bot_task = None
    from app.config import settings
    if settings.telegram_bot_token:
        bot_task = asyncio.create_task(run_telegram_bot())
    try:
        yield
    finally:
        if bot_task is not None:
            bot_task.cancel()
            try:
                await bot_task
            except asyncio.CancelledError:
                pass


app = FastAPI(title="Вспышка — заказ продуктов", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(products.router)
app.include_router(orders.router)
app.include_router(admin.router)
app.include_router(settings.router)
app.include_router(categories.router)
app.mount("/uploads", StaticFiles(directory=str(UPLOADS_DIR)), name="uploads")

# В Docker отдаём собранный фронт (SPA) с одной точки входа
STATIC_DIR = Path(__file__).resolve().parent.parent.parent / "dist"
if STATIC_DIR.is_dir():
    app.mount("/", StaticFiles(directory=str(STATIC_DIR), html=True), name="spa")


@app.get("/api/health")
def health():
    return {"status": "ok"}
