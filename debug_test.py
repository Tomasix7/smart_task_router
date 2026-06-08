"""Диагностика ошибок"""
import sys
import traceback

try:
    print("1. Загрузка dotenv...")
    from dotenv import load_dotenv
    load_dotenv()
    print("   ✓ dotenv загружен")
    
    print("2. Импорт agent...")
    from agent import root_agent
    print("   ✓ root_agent импортирован")
    
    print("3. Импорт InMemoryRunner...")
    from google.adk.runners import InMemoryRunner
    print("   ✓ InMemoryRunner импортирован")
    
    print("4. Создание runner...")
    runner = InMemoryRunner(agent=root_agent)
    print("   ✓ runner создан")
    
    print("\n✅ Все импорты успешны!")
    
except Exception as e:
    print(f"\n❌ ОШИБКА:")
    print(f"Тип: {type(e).__name__}")
    print(f"Сообщение: {e}")
    print("\nПолный traceback:")
    traceback.print_exc()
    sys.exit(1)

