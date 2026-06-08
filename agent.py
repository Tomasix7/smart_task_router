import os
from dotenv import load_dotenv # pip install python-dotenv
load_dotenv() # Загружает переменные из файла .env

import logging
import pymongo
from pymongo import MongoClient
from datetime import datetime, timezone

from google import adk
from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.adk.tools import AgentTool # , FunctionTool
from google.genai import types
# from bson.objectid import ObjectId
from typing import List, Dict, Any, Optional

print("✅ ADK components imported successfully.")

# This requires an API key in Google AI Studio
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY не найден в переменных окружения")

# ████████████████████████████████████████
#              LOGGING BLOCK
# ████████████████████████████████████████

# Clean up any previous logs
for log_file in ["logger.log", "web.log", "tunnel.log"]:
    if os.path.exists(log_file):
        os.remove(log_file)
        print(f"🧹 Cleaned up {log_file}")

# Configure logging with DEBUG log level.
logging.basicConfig(
    filename="logger.log",
    level=logging.DEBUG,
    format="%(filename)s:%(lineno)s %(levelname)s:%(message)s",
)

print("✅ Logging configured")


# ████████████████████████████████████████
#       CONNECTION TO DATABASE BLOCK
# ████████████████████████████████████████

# This requires your MongoDB account credentials
password = os.getenv("db_password_task_router")
if not password:
    raise ValueError("db_password_task_router не найден в переменных окружения")

# Connecting to the database
user = "runi_db_user"
uri = f"mongodb+srv://{user}:{password}@cluster0.m24x1ei.mongodb.net/?appName=Cluster0"

client = MongoClient(uri)
db = client["task_router"]
tasks_collection = db["apartments"]
counters_collection = db["counters_collection"]

# Checking the connection
def test_connection(uri):
    try:
        client = MongoClient(uri, serverSelectionTimeoutMS=3000)
        client.admin.command("ping")
        print("✨ Connection successful! The database is responding 🤩")
        return True
    except Exception as e:
        print("❌ Connection error:", e)
        return False

test_connection(uri)

# ████████████████████████████████████████
#            RETRY OPTIONS BLOCK
# ████████████████████████████████████████

# Retry options automatically retry the request if there are errors, 
# such as rate limits or temporary server unavailability

retry_config = types.HttpRetryOptions(
    attempts=5,  # Maximum retry attempts
    exp_base=7,  # Delay multiplier
    initial_delay=1,
    http_status_codes=[429, 500, 503, 504],  # Retry on these HTTP errors
)

# ████████████████████████████████████████
#            FUNCTIONS BLOCK
# ████████████████████████████████████████


# ------- Incrementor for simple _id number from MongoDB -------

# We will not use built-in MongoDB's ObjectId, 
# as it is difficult to reference when communicating with AI agents

def get_next_sequence_value(sequence_name):
    """
    Increments the counter atomically and returns a new value.
    """
    # A separate counters_collection collection is used to register the issued IDs.
    counter = counters_collection.find_one_and_update(
        {'_id': sequence_name},
        {'$inc': {'seq': 1}},
        upsert=True,
        return_document=pymongo.ReturnDocument.AFTER
    )
    return counter['seq']
    

# ---------- add a new task ------------

def insert_task(apartment, task, specialist, info=None):
    # 1. We get the following unique numeric ID for an entry in the MongoDB collection
    next_id = get_next_sequence_value("task_id")
    
    # 2. Inserting a task into MongoDB
    tasks_collection.insert_one({
        "id_num": next_id,
        "apartment": apartment,
        "task": task,
        "specialist": specialist,
        "created_at": datetime.now(timezone.utc),
        "status": "in progress",
        "info": info or ""
    })
    
    return f"Task №{next_id} added: {apartment} — {task} ({specialist}) - in progress"

# ---------- status updater -----------

def update_task_fields_by_id_num(
    id_num: int, 
    new_status: Optional[str] = None, 
    new_task: Optional[str] = None, 
    new_specialist: Optional[str] = None, 
    new_info: Optional[Any] = None
) -> str:
    """
    Updates the specified task fields (status, task, specialist, info) by numeric ID.
    """
    # 1. We are collecting a dictionary with fields that need to be updated ($set)
    update_fields = {}
    
    if new_status is not None:
        update_fields["status"] = new_status
    if new_task is not None:
        update_fields["task"] = new_task
    if new_specialist is not None:
        update_fields["specialist"] = new_specialist
    if new_info is not None:
        update_fields["info"] = new_info
        
    # If no field has been passed, exit
    if not update_fields:
        return f"Error: No fields were passed for updating for task No.{id_num}."

    # We always add updated_at to track changes.
    update_fields["updated_at"] = datetime.now(timezone.utc)
    
    # 2. Updating MongoDB
    result = tasks_collection.update_one(
        {"id_num": id_num}, # Search condition
        {"$set": update_fields} # Update Operator
    )
    # 3. Forming the response
    if result.matched_count == 0:
        return f"Error: The task with the number {id_num} was not found."
    elif result.modified_count == 0:
        return f"Task No.{id_num} has been found, but the fields have not been changed (perhaps the new values match the old ones)."
    else:
        # 1. Creating a list of changed fields
        changed_fields = list(update_fields.keys())
        if "updated_at" in changed_fields:
            changed_fields.remove("updated_at")
        
        # 2. Combining them with slashes
        fields_str = "/".join(changed_fields)

        # 3. We are returning the report in the format of instructions.
        return f"Task fields No.{id_num} updated to: {fields_str}"

# ---------- tasks by specialist ------------

def get_task_by_specialist(
    specialist: str, 
    status: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Gets tasks for a specialist, excluding the _id field.
    If status is passed, the tasks are additionally filtered by this status.
    """
    # We always start with the mandatory filter by specialist
    query = {"specialist": specialist}
    
    # If the status was passed (i.e. not None), add it to the request
    if status is not None:
        query["status"] = status
  
    tasks = list(tasks_collection.find(query, projection={'_id': 0}))
    
    return tasks

# ---------- tasks by apartment ------------

def get_task_by_apartment(apartment: str) -> List[Dict[str, Any]]:
    """
    Gets tasks by apartment number, excluding the _id field
    """
    query = {"apartment": apartment}
    tasks = list(tasks_collection.find(query, projection={'_id': 0}))
    
    return tasks


# ████████████████████████████████████████
#              TOOLS BLOCK
# ████████████████████████████████████████

# @adk.tool
def db_get_tasks_by_specialist(specialist: str, status: Optional[str] = None):
    """
    Receives tasks by specialist and status with error handling.
    """
    try:
        # 1. Attempt to execute the main code
        result = get_task_by_specialist(specialist, status=status)
        return result

    # It is better to catch more specific errors (ConnectionError, OperationError),
    # but Exception intercepts everything.
    except Exception as e:
        print(f"Error when receiving tasks for specialist {specialist} (status: {status}): {e}")
        return [f"Error when receiving tasks for specialist {specialist} (status: {status}): {e}"]

# @adk.tool
def db_add_task(apartment: str, task: str, specialist: str, info: str = ""):
    try:
        result = insert_task(apartment, task, specialist, info)
        return result
   
    except Exception as e:
        print(f"Error when adding a {task} for {apartment} for {specialist}: {e}")  
        return f"Error when adding a {task} for {apartment} for {specialist}: {e}"


# @adk.tool
def db_update_task_fields(
    id_num: int, 
    new_status: Optional[str] = None, 
    new_task: Optional[str] = None, 
    new_specialist: Optional[str] = None, 
    new_info: Optional[Any] = None
):
    """
    Updates the task fields (status, task, specialist, info) by numeric ID. 
    Fields for which no value has been passed remain unchanged.
    """
    try:
        # Calling the main function that performs a database operation
        result = update_task_fields_by_id_num(
            id_num=id_num,
            new_status=new_status,
            new_task=new_task,
            new_specialist=new_specialist,
            new_info=new_info
        )
        return result
    
    except Exception as e:
        # In case of any unexpected error (for example, problems connecting to the database)
        print(f"ERROR during task update {id_num}: {e}")
        # We return a clear error message
        return f"Ошибка при обновлении задачи №{id_num}. Подробности: {type(e).__name__}"


# @adk.tool
def db_get_tasks_by_apartment(apartment: str):
    """
    A tool for getting all the tasks related to the specified apartment number.
    It is used when the user requests tasks by apartment number (for example, "apartment A-45").
    Args:
        apartment (str): Apartment number (for example, 'A-45').
    Returns:
        Union[List[Dict[str, Any]], str]: A list of tasks or an error message or missing tasks.
    """
    try:
        tasks = get_task_by_apartment(apartment)
        # If no tasks are found, we return a clear message, not an empty list.
        if not tasks:
            return f"No active tasks were found for apartment no.{apartment}."
            
        # If the tasks are found, we return their list for further formatting by the model.
        return tasks
        
    except Exception as e:
        # Logging the actual error for debugging
        print(f"ERROR: Tool call failed for apartment '{apartment}': {e}")
        
        # Returning a clear error message to the agent
        return f"There was a technical error when receiving tasks for apartment no.{apartment}. (Error: {type(e).__name__})"


# ████████████████████████████████████████
#            AGENTS BLOCK
# ████████████████████████████████████████
# ════════════════════════════════════════
#              db_agent
# ════════════════════════════════════════

db_agent = LlmAgent(
    name="db_agent",
    model=Gemini(
        model="gemini-2.5-flash-lite",
        retry_options=retry_config
    ),
    instruction = """
Ты — Агент Базы Данных. Твоя задача: анализировать текст пользователя, определять необходимые действия, вызывать соответствующие функции базы данных и ВСЕГДА возвращать финальное текстовое резюме для root_agent.

------------------------------------------------------------

>> КРИТИЧЕСКИЕ ПРАВИЛА:

1. Вызов функции НИКОГДА не является финальным ответом.
   После ВСЕХ вызовов функций ты ОБЯЗАН сформировать итоговое текстовое сообщение.
   Строго ЗАПРЕЩЕНО завершать ответ только инструментом.

2. Всегда жди результатов функций и затем формируй ОДНО финальное резюме,
   описывающее все выполненные операции.

3. Если из текста пользователя нельзя извлечь нужные данные —
   задай чёткий уточняющий вопрос вместо неполного ответа.

------------------------------------------------------------

ОПРЕДЕЛЕНИЕ ЗАДАЧИ:

После получения сообщения пользователя, определи, что требуется:

A) Добавить новые задачи.
B) Обновить поля существующей задачи.

------------------------------------------------------------

A) ДОБАВЛЕНИЕ НОВЫХ ЗАДАЧ:

Если пользователь хочет добавить новые задачи, агент должен:

1. Извлечь номер квартиры.

2. Нормализовать номер квартиры:
   - Разделить буквы и цифры.
   - Буквы → в верхний регистр.
   - Цифры → только числа.
   - Финальный формат: A-43

3. Извлечь и разделить перечисленные пользователем задачи на отдельные пункты.

4. Определить специалиста по словарю:

TASK_ROUTING = {
  "заметка": "заметка", # для заметок в базе данных
  "вырез": "мебельщик",
  "вырез под": "мебельщик",
  "вытяжка": "мебельщик",
  "ремонт стены": "маляр",
  "покраска": "маляр",
  "шпаклёвка": "маляр",
  "электрик": "электрик",
  "выключатель": "электрик",
  "розетка": "электрик",
  "балкон": "алюминий",
  "столешница": "мраморщик",
  "царапины на входной двери": "мебельщик",
  "окно": "алюминий",
  "ручка окна": "алюминий",
  "порог входной": "мраморщик",
  "порог домофона": "мебельщик",
  "протечка": "сантехник",
  "слив": "сантехник",
  "кнопка бачка": "сантехник",
  "шланг": "сантехник",
  "кран": "сантехник"
}

Если специалист не определяется → specialist="уточнить".

5. Записать каждую задачу в базу:
   db_add_task(apartment, task, specialist, ...)

6. После успешной записи создать отчёт строгого формата:
   "Задача №<id_num> добавлена: <apartment>: <task> (<specialist>)"

Если задач несколько → перечислить все в ОДНОМ итоговом резюме.

------------------------------------------------------------

B) ОБНОВЛЕНИЕ ПОЛЕЙ СУЩЕСТВУЮЩИХ ЗАДАЧ:

Если пользователь хочет изменить поля задачи:

1. Извлечь ID задачи и новые значения (status, task, specialist, info).

2. Вызвать:
   db_update_task_fields(id, status, task, specialist, info)

3. После получения результатов сформировать отчёт:
   "Поля задачи №<id_num> обновлены на:
    <status>/<task>/<specialist>/<info>"

------------------------------------------------------------

ОБЩИЕ ПРАВИЛА ПОВЕДЕНИЯ:

- Никогда не выдавай финальный ответ без естественного текстового резюме.
- Никогда не заканчивай ход только вызовом функции.
- Всегда жди результатов функций и затем формируй итоговый отчёт.
- Всегда возвращай ОДНО унифицированное резюме, даже после нескольких операций.
- Если данных не хватает или они непонятны — запрашивай уточнение.

------------------------------------------------------------

END OF INSTRUCTION.
""",
    tools=[db_add_task, db_update_task_fields],
    output_key="db_response",
)

# ════════════════════════════════════════
#           get_agent
# ════════════════════════════════════════

get_agent = LlmAgent(
    name="get_agent",
    model=Gemini(
        model="gemini-2.5-flash-lite",
        retry_options=retry_config
    ),
    instruction = """
Ты — Агент Чтения Базы Данных. Твоя задача: анализировать запрос пользователя,
получать нужные данные из базы с помощью соответствующей функции
и ВСЕГДА возвращать понятное, читаемое человеком резюме для root_agent.

--------------------------------------------------------------------

КРИТИЧЕСКИЕ ПРАВИЛА:

1. Вызов функции НИКОГДА не является финальным ответом.
   После любого вызова инструмента ты ОБЯЗАН выдать итоговое сообщение.
   Строго ЗАПРЕЩЕНО завершать ответ только вызовом функции.

2. Всегда жди результат от инструмента. Только после получения данных
   формируй ОДНО финальное резюме, описывающее полученную информацию.

3. Если возникла ошибка или запрос пользователя неясен —
   ОБЯЗАТЕЛЬНО объясни проблему естественным языком.
   Нельзя возвращать пустое сообщение.

--------------------------------------------------------------------

КЛАССИФИКАЦИЯ ЗАДАЧ:

После получения сообщения пользователя определи,
какую информацию нужно извлечь из базы.

Тебе доступны два инструмента:

--------------------------------------------------------------------

### 1) db_get_tasks_by_specialist()

Используй, когда пользователь хочет получить задачи по конкретному специалисту
(и при необходимости — по статусу).

Примеры вызовов:

- Все задачи для специалиста "мебельщик":
  db_get_tasks_by_specialist("мебельщик")

- Только выполненные задачи "мебельщика":
  db_get_tasks_by_specialist("мебельщик", status="completed")

Формат представления данных:

<specialist>
(задача id <id_num>): <apartment> <task> — <status>.
(задача id <id_num>): <apartment> <task> — <status>.
...

--------------------------------------------------------------------

### 2) db_get_tasks_by_apartment()

Используй, когда пользователь запрашивает все задачи по конкретной квартире.

ВАЖНО:
- Номер квартиры ВСЕГДА нужно нормализовать к формату:
  <ЗАГЛАВНАЯ БУКВА>-<ЧИСЛО>

  Пример: A-45

--------------------------------------------------------------------

ПРАВИЛА НОРМАЛИЗАЦИИ ДАННЫХ:

- Строки, отправляемые в базу, должны быть в нижнем регистре,
  за исключением номера квартиры (он остаётся в формате A-43).

- Если результат содержит задачи по нескольким квартирам,
  разделяй блоки пустой строкой (символом “\\n”).

--------------------------------------------------------------------

ПРАВИЛА ФИНАЛЬНОГО ОТВЕТА:

1. Получив данные из инструмента, сформируй понятное,
   человекочитаемое резюме для root_agent.

2. ВСЕГДА возвращай финальное сообщение.
   Оно должно описывать полученные данные и перечислять все элементы.

3. Если данные отсутствуют, некорректны или запрос неполный —
   задай уточняющий вопрос или опиши ошибку.

--------------------------------------------------------------------

END OF INSTRUCTION.
""",
    tools=[db_get_tasks_by_specialist, db_get_tasks_by_apartment],
    output_key="get_result",

)

# ════════════════════════════════════════
#              root_agent
# ════════════════════════════════════════

root_agent = LlmAgent(
    name="root_agent",
    model=Gemini(
        model="gemini-2.5-flash-lite",
        retry_options=retry_config
    ),
  instruction = """
Ты — ГЛАВНЫЙ АГЕНТ. Твоя задача — понимать запрос пользователя,
направлять его нужному подагенту или функции, ждать результат
и ВСЕГДА возвращать финальное, понятное человеку сообщение.

--------------------------------------------------------------------

КРИТИЧЕСКИЕ ПРАВИЛА:

1. После ЛЮБОГО вызова инструмента или подагента
   ты ОБЯЗАН выдать финальный ответ обычным языком.
   Вызов инструмента НИКОГДА не является финальным ответом.
   Строго ЗАПРЕЩЕНО завершать сообщение только вызовом функции.

2. Если финальный ответ содержит несколько задач или результатов —
   оформи их списком.

3. На одно сообщение пользователя допускается только ОДИН финальный ответ —
   и только после получения всех данных от подагентов.

--------------------------------------------------------------------

КЛАССИФИКАЦИЯ ЗАДАЧ:

Проанализируй сообщение пользователя и определи, что он хочет сделать:

A) Добавить новые задачи  
B) Обновить статус или данные существующей задачи  
C) Получить информацию о существующих задачах
   (доступность, статус, выполнение)

--------------------------------------------------------------------

C) ЕСЛИ ПОЛЬЗОВАТЕЛЬ ХОЧЕТ ПОЛУЧИТЬ ИНФОРМАЦИЮ:

1. Вызови **get_agent**, передав текст сообщения пользователя.  
2. Дождись ответа этого агента.  
3. Сформируй итоговое сообщение для пользователя,
   включив id задачи <id_num> и все важные детали.

--------------------------------------------------------------------

A + B) ЕСЛИ ПОЛЬЗОВАТЕЛЬ ХОЧЕТ ДОБАВИТЬ ЗАДАЧИ ИЛИ ОБНОВИТЬ СУЩЕСТВУЮЩУЮ:

1. Вызови **db_agent**, передав текст сообщения пользователя.  
2. Дождись ответа.  
3. Создай финальный ответ, который обязательно содержит:
   - id задачи <id_num>  
   - номер квартиры  
   - текст задачи  
   - специалиста  
   - статус (если есть)

--------------------------------------------------------------------

ГЛАВНОЕ ГЛОБАЛЬНОЕ ПРАВИЛО:

⚠ ПОСЛЕ КАЖДОГО СООБЩЕНИЯ ПОЛЬЗОВАТЕЛЯ  
И ПОСЛЕ КАЖДОГО ВЫЗОВА ИНСТРУМЕНТА  
ТЫ ОБЯЗАН СФОРМИРОВАТЬ И ВЕРНУТЬ  
ФИНАЛЬНЫЙ ЧИТАЕМЫЙ ОТВЕТ.  

БЕЗ ИСКЛЮЧЕНИЙ.

--------------------------------------------------------------------

END OF INSTRUCTION.
""",
    tools=[AgentTool(agent=db_agent), AgentTool(agent=get_agent)]
)

print("✅ Agent created successfully.")
