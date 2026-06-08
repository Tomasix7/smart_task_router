"""
Вспомогательный модуль для работы с root_agent
Содержит функцию для получения чистого ответа без логов
"""
import logging
import asyncio
from google.adk.runners import InMemoryRunner
from google.genai import types
from agent import root_agent

# Настраиваем логирование только для ошибок (подавляем DEBUG и INFO)
logging.getLogger("google.adk").setLevel(logging.WARNING)
logging.getLogger("google.genai").setLevel(logging.WARNING)
logging.getLogger("google.adk.runners").setLevel(logging.WARNING)
logging.getLogger("google.adk.agents").setLevel(logging.WARNING)

# Создаем runner один раз
_runner = None


def get_runner() -> InMemoryRunner:
    """
    Получает или создает runner для root_agent (singleton)
    
    Returns:
        InMemoryRunner instance
    """
    global _runner
    if _runner is None:
        _runner = InMemoryRunner(agent=root_agent)
    return _runner


async def get_clean_response(user_message: str) -> str:
    """
    Получает чистый ответ от root_agent без отладочных логов
    
    Args:
        user_message: Сообщение пользователя
        
    Returns:
        Ответ от агента в виде строки
    """
    try:
        runner = get_runner()
        
        # Используем run_debug() с quiet=True для подавления логов
        # и извлекаем финальный ответ из событий
        events = await runner.run_debug(
            user_message,
            quiet=True,  # Подавляем вывод в консоль
            verbose=False  # Не показываем детальные логи
        )
        
        # Извлекаем финальный ответ из событий
        # Ищем событие с is_final_response() = True или последнее событие с текстом
        final_response = None
        
        # Сначала ищем финальный ответ (событие с is_final_response() = True)
        for event in reversed(events):  # Идем с конца
            if event.is_final_response() and event.content and event.content.parts:
                # Собираем весь текст из всех частей события
                text_parts = []
                for part in event.content.parts:
                    if hasattr(part, 'text') and part.text:
                        text_parts.append(part.text)
                if text_parts:
                    final_response = ' '.join(text_parts)
                    break
        
        # Если не нашли финальный ответ, берем последнее событие с текстом
        if not final_response:
            for event in reversed(events):
                if event.content and event.content.parts:
                    text_parts = []
                    for part in event.content.parts:
                        if hasattr(part, 'text') and part.text:
                            text_parts.append(part.text)
                    if text_parts:
                        final_response = ' '.join(text_parts)
                        break
        
        # Если все еще не нашли, проверяем output_transcription
        if not final_response:
            for event in reversed(events):
                if hasattr(event, 'output_transcription') and event.output_transcription:
                    if hasattr(event.output_transcription, 'text') and event.output_transcription.text:
                        final_response = event.output_transcription.text
                        break
        
        return final_response if final_response else "Не получен ответ от агента"
        
    except Exception as e:
        logging.error(f"Ошибка при получении ответа от агента: {e}", exc_info=True)
        return f"❌ Произошла ошибка: {str(e)}"

