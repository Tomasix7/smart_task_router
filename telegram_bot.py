import os
import logging
import asyncio
from dotenv import load_dotenv

from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from aiohttp import web

from agent_helper import get_clean_response

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
if not TELEGRAM_BOT_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN не найден в переменных окружения")

WEBHOOK_URL = os.getenv("WEBHOOK_URL")
WEBHOOK_PATH = os.getenv("WEBHOOK_PATH", "/webhook")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "your-secret-token")

PORT = int(os.getenv("PORT", 8000))

USE_WEBHOOK = bool(WEBHOOK_URL)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

bot = Bot(
    token=TELEGRAM_BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
dp = Dispatcher()

# ------------------------------------------------------
#       🛡️ Белый список разрешённых пользователей
# ------------------------------------------------------
ALLOWED_USERS = {
    514396790,   # ← сюда добавь свои Telegram ID
}
# ------------------------------------------------------


@dp.message(Command("start"))
async def cmd_start(message: Message):
    if message.from_user.id not in ALLOWED_USERS:
        logger.warning(f"⛔ Отказано пользователю {message.from_user.id}")
        await message.answer("Ты не в списке разрешённых 😘")
        return

    await message.answer(
        "👋 Привет! Я бот для управления задачами.\n\n"
        "Я могу:\n"
        "• Добавлять новые задачи\n"
        "• Обновлять статус задач\n"
        "• Получать информацию о задачах\n\n"
        "Просто напишите мне, что нужно сделать!\n\n"
        "Пример: <i>Добавь задачу для квартиры A-45: починить кран на кухне</i>"
    )


@dp.message(Command("help"))
async def cmd_help(message: Message):
    if message.from_user.id not in ALLOWED_USERS:
        logger.warning(f"⛔ Отказано пользователю {message.from_user.id}")
        await message.answer("Ты мне не подходишь 😘")
        return

    await message.answer( 
        "📖 <b>Справка по использованию бота</b>\n\n"
        "<b>Добавление задачи:</b>\n"
        "Напишите: <i>Добавь задачу для квартиры [номер]: [описание задачи]</i>\n\n"
        "<b>Обновление задачи:</b>\n"
        "Напишите: <i>Обнови задачу №[номер]: статус [новый статус]</i>\n\n"
        "<b>Получение информации:</b>\n"
        "Напишите: <i>Покажи задачи для квартиры [номер]</i>\n"
        "или: <i>Покажи задачи для специалиста [название]</i>\n\n"
        "Просто опишите, что вам нужно, и я постараюсь помочь!")


@dp.message()
async def handle_message(message: Message):
    # Проверка доступа
    if message.from_user.id not in ALLOWED_USERS:
        logger.warning(f"⛔ Попытка НЕразрешённого доступа от {message.from_user.id}")
        await message.answer("Тебе сюда нельзя 😘")
        return

    user_text = message.text
    await bot.send_chat_action(chat_id=message.chat.id, action="typing")

    try:
        response = await get_clean_response(user_text)
        await message.answer(response)

    except Exception as e:
        logger.error(f"Ошибка при обработке сообщения: {e}", exc_info=True)
        await message.answer("❌ Ошибка! Попробуй ещё раз.")


async def on_startup(bot: Bot) -> None:
    if USE_WEBHOOK:
        print("🚀 Запуск через WEBHOOK!")
        webhook_url = f"{WEBHOOK_URL}{WEBHOOK_PATH}"
        await bot.set_webhook(
            url=webhook_url,
            secret_token=None if WEBHOOK_SECRET == "your-secret-token" else WEBHOOK_SECRET,
            drop_pending_updates=True
        )
        logger.info(f"🎯 Webhook установлен: {webhook_url}")
    else:
        print("🌀 Запуск через POLLING!")
        await bot.delete_webhook(drop_pending_updates=True)
        logger.info("Webhook удалён, используется polling")


async def on_shutdown(bot: Bot) -> None:
    if USE_WEBHOOK:
        await bot.delete_webhook()
        logger.info("Webhook удалён")
    logger.info("Бот остановлен")


async def main():
    logger.info("Запуск Telegram-бота…")
    logger.info(f"Режим: {'Webhook' if USE_WEBHOOK else 'Polling'}")

    if USE_WEBHOOK:
        app = web.Application()

        webhook_requests_handler = SimpleRequestHandler(
            dispatcher=dp,
            bot=bot,
            secret_token=None if WEBHOOK_SECRET == 'your-secret-token' else WEBHOOK_SECRET,
        )
        webhook_requests_handler.register(app, path=WEBHOOK_PATH)

        setup_application(app, dp, bot=bot)

        await on_startup(bot)

        runner = web.AppRunner(app)
        await runner.setup()

        site = web.TCPSite(runner, host="0.0.0.0", port=PORT)
        await site.start()

        logger.info(f"Веб-сервер запущен на порту {PORT}")

        try:
            await asyncio.Event().wait()
        except KeyboardInterrupt:
            logger.info("Остановка…")
        finally:
            await on_shutdown(bot)
            await runner.cleanup()

    else:
        await on_startup(bot)
        try:
            await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
        finally:
            await on_shutdown(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}", exc_info=True)

