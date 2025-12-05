"""
Telegram-бот для работы с root_agent
Использует aiogram 3.x с полной асинхронной поддержкой
Поддерживает как polling (локально/Docker), так и webhook (Heroku) режимы
"""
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

# Импортируем функцию для получения чистого ответа
from agent_helper import get_clean_response

# Загружаем переменные окружения
load_dotenv()

# Получаем токен бота из переменных окружения
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
if not TELEGRAM_BOT_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN не найден в переменных окружения")

# Настройки для webhook (Heroku)
WEBHOOK_URL = os.getenv("WEBHOOK_URL")  # Например: https://your-app.herokuapp.com
WEBHOOK_PATH = os.getenv("WEBHOOK_PATH", "/webhook")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "your-secret-token")

# Порт для Heroku (Heroku автоматически устанавливает переменную PORT)
PORT = int(os.getenv("PORT", 8000))

# Определяем режим работы: webhook или polling
USE_WEBHOOK = bool(WEBHOOK_URL)

# Настройка логирования для бота
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Инициализация бота и диспетчера
bot = Bot(
    token=TELEGRAM_BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
dp = Dispatcher()


@dp.message(Command("start"))
async def cmd_start(message: Message):
    """
    Обработчик команды /start
    """
    welcome_text = (
        "👋 Привет! Я бот для управления задачами.\n\n"
        "Я могу:\n"
        "• Добавлять новые задачи\n"
        "• Обновлять статус задач\n"
        "• Получать информацию о задачах\n\n"
        "Просто напишите мне, что нужно сделать!\n\n"
        "Пример: <i>Добавь задачу для квартиры A-45: починить кран на кухне</i>"
    )
    await message.answer(welcome_text)


@dp.message(Command("help"))
async def cmd_help(message: Message):
    """
    Обработчик команды /help
    """
    help_text = (
        "📖 <b>Справка по использованию бота</b>\n\n"
        "<b>Добавление задачи:</b>\n"
        "Напишите: <i>Добавь задачу для квартиры [номер]: [описание задачи]</i>\n\n"
        "<b>Обновление задачи:</b>\n"
        "Напишите: <i>Обнови задачу №[номер]: статус [новый статус]</i>\n\n"
        "<b>Получение информации:</b>\n"
        "Напишите: <i>Покажи задачи для квартиры [номер]</i>\n"
        "или: <i>Покажи задачи для специалиста [название]</i>\n\n"
        "Просто опишите, что вам нужно, и я постараюсь помочь!"
    )
    await message.answer(help_text)


@dp.message()
async def handle_message(message: Message):
    """
    Обработчик всех текстовых сообщений
    """
    user_text = message.text
    
    # Показываем индикатор печати
    await bot.send_chat_action(chat_id=message.chat.id, action="typing")
    
    try:
        # Получаем ответ от агента через helper функцию
        response = await get_clean_response(user_text)
        
        # Отправляем ответ пользователю
        await message.answer(response)
        
    except Exception as e:
        logger.error(f"Ошибка при обработке сообщения: {e}", exc_info=True)
        await message.answer(
            "❌ Произошла ошибка при обработке вашего сообщения. "
            "Попробуйте еще раз или обратитесь к администратору."
        )


async def on_startup(bot: Bot) -> None:
    """
    Функция, выполняемая при запуске бота (для webhook режима)
    """
    if USE_WEBHOOK:
        webhook_url = f"{WEBHOOK_URL}{WEBHOOK_PATH}"
        await bot.set_webhook(
            url=webhook_url,
            secret_token=WEBHOOK_SECRET if WEBHOOK_SECRET != "your-secret-token" else None,
            drop_pending_updates=True
        )
        logger.info(f"Webhook установлен: {webhook_url}")
    else:
        await bot.delete_webhook(drop_pending_updates=True)
        logger.info("Webhook удален, используется polling режим")


async def on_shutdown(bot: Bot) -> None:
    """
    Функция, выполняемая при остановке бота
    """
    if USE_WEBHOOK:
        await bot.delete_webhook()
        logger.info("Webhook удален")
    logger.info("Бот остановлен")


async def main():
    """
    Главная функция для запуска бота
    """
    logger.info("Запуск Telegram-бота...")
    logger.info(f"Режим работы: {'Webhook' if USE_WEBHOOK else 'Polling'}")
    
    if USE_WEBHOOK:
        # Webhook режим для Heroku
        # Создаем aiohttp приложение
        app = web.Application()
        
        # Настраиваем webhook handler
        webhook_requests_handler = SimpleRequestHandler(
            dispatcher=dp,
            bot=bot,
            secret_token=WEBHOOK_SECRET if WEBHOOK_SECRET != "your-secret-token" else None,
        )
        webhook_requests_handler.register(app, path=WEBHOOK_PATH)
        
        # Настраиваем приложение
        setup_application(app, dp, bot=bot)
        
        # Выполняем startup действия
        await on_startup(bot)
        
        # Создаем runner для веб-сервера
        runner = web.AppRunner(app)
        await runner.setup()
        
        # Создаем сайт на указанном порту
        site = web.TCPSite(runner, host="0.0.0.0", port=PORT)
        await site.start()
        
        logger.info(f"Веб-сервер запущен на порту {PORT}")
        logger.info(f"Webhook URL: {WEBHOOK_URL}{WEBHOOK_PATH}")
        
        # Ожидаем бесконечно (или до получения сигнала остановки)
        try:
            await asyncio.Event().wait()
        except KeyboardInterrupt:
            logger.info("Получен сигнал остановки")
        finally:
            await on_shutdown(bot)
            await runner.cleanup()
    else:
        # Polling режим для локальной разработки и Docker
        await on_startup(bot)
        try:
            await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
        finally:
            await on_shutdown(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Бот остановлен пользователем")
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}", exc_info=True)

