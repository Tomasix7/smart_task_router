"""
Простой тест для быстрой проверки root_agent
"""
import asyncio
from dotenv import load_dotenv
from google.adk.runners import InMemoryRunner
from agent import root_agent

load_dotenv()

async def main():
    runner = InMemoryRunner(agent=root_agent)
    
    response = await runner.run(
        session_id="test_session",
        user_id="test_user",
        new_message="v21: Царапины на полированной поверхности гарнитура, дверка вышла из петли"
    )
    
    print(response)

if __name__ == "__main__":
    asyncio.run(main())

