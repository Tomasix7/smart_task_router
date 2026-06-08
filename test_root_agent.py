"""
Тестовый скрипт для отправки сообщения root_agent
Использует InMemoryRunner, как в Kaggle

Использование:
    python test_root_agent.py                    # Запуск стандартных тестов
    python test_root_agent.py "ваше сообщение"   # Быстрый тест с вашим сообщением
"""
import os
import sys
import asyncio
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# Импортируем функцию для получения чистого ответа
from agent_helper import get_clean_response


async def test_root_agent(test_message: str):
    """
    Отправляет тестовое сообщение root_agent и выводит результат
    
    Args:
        test_message: Сообщение для отправки агенту
    """
    print("=" * 60)
    print("Тестирование root_agent")
    print("=" * 60)
    print(f"📤 Запрос: {test_message}")
    print("-" * 60)
    print("⏳ Обработка...")
    
    try:
        # Получаем ответ от агента через helper функцию (без лишних логов)
        response = await get_clean_response(test_message)
        
        print("\n" + "=" * 60)
        print("✅ ОТВЕТ АГЕНТА:")
        print("=" * 60)
        print(response)
        print("=" * 60)
        
    except Exception as e:
        print("\n" + "=" * 60)
        print(f"❌ Ошибка: {e}")
        print(f"Тип: {type(e).__name__}")
        print("=" * 60)
        import traceback
        traceback.print_exc()


async def run_tests():
    """
    Запускает несколько тестовых сообщений
    """
    # Тест 1: Добавление новой задачи
    # test_message_1 = "исправь поле task задачи №45 на 'заделать трещину на стене', поле specialist на 'painter'"
    test_message_1 = "покажи задачи для квартиры A-45"
    await test_root_agent(test_message_1)
    
    print("\n\n")
    
    # # Тест 2: Пример из Kaggle
    # test_message_2 = "в34: "
    # await test_root_agent(test_message_2)


if __name__ == "__main__":
    # Если передано сообщение через аргументы командной строки
    if len(sys.argv) > 1:
        # Объединяем все аргументы в одно сообщение
        test_message = " ".join(sys.argv[1:])
        print("🚀 Быстрый тест с вашим сообщением\n")
        asyncio.run(test_root_agent(test_message))
    else:
        # Запускаем стандартные тесты
        asyncio.run(run_tests())

