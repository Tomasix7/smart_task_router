# Проверка Docker и размера образа

## Проблема: Docker Desktop не запущен

Если вы видите ошибку:
```
ERROR: error during connect: Head "http://%2F%2F.%2Fpipe%2FdockerDesktopLinuxEngine/_ping"
```

Это означает, что **Docker Desktop не запущен**.

## Решение

### 1. Запустите Docker Desktop
- Найдите "Docker Desktop" в меню Пуск
- Запустите приложение
- Дождитесь полной загрузки (иконка в системном трее перестанет мигать)

### 2. Проверьте подключение
```powershell
docker info
```

Если команда выполняется без ошибок, Docker готов к работе.

### 3. Соберите образ
```powershell
docker build -t smart-task-router .
```

### 4. Проверьте размер образа
```powershell
docker images smart-task-router
```

## Альтернативные способы проверки размера

### Способ 1: Использование Heroku CLI (если уже настроен)
```bash
# Войдите в Heroku Container Registry
heroku container:login

# Соберите и отправьте образ (Heroku покажет размер)
heroku container:push web
```

### Способ 2: Оценка размера по зависимостям

Примерный размер зависимостей:
- `python:3.11-slim`: ~120 МБ
- `google-adk`: ~50-100 МБ
- `google-genai`: ~20-30 МБ
- `aiogram`: ~10-20 МБ
- `pymongo`: ~10-20 МБ
- `aiohttp`: ~5-10 МБ
- Другие зависимости: ~10-20 МБ
- **Итого:** ~225-320 МБ

Плюс код приложения (~1-5 МБ) = **~230-325 МБ** (в пределах лимита 500 МБ)

### Способ 3: Проверка через requirements.txt

Можно оценить размер, проверив размер установленных пакетов:
```powershell
# Установите зависимости в виртуальном окружении
pip install -r requirements.txt

# Проверьте размер (примерно)
pip show google-adk | Select-String "Location"
```

## Если Docker Desktop недоступен

### Вариант 1: Использовать WSL2
Если у вас установлен WSL2, можно использовать Docker в WSL2:
```bash
wsl
docker build -t smart-task-router .
```

### Вариант 2: Развернуть напрямую на Heroku
Heroku соберет образ автоматически при развертывании:
```bash
heroku container:push web
```

Heroku покажет размер образа в логах сборки.

## Быстрая проверка перед развертыванием

Если Docker недоступен, но вы хотите развернуть на Heroku:

1. Убедитесь, что все файлы готовы:
   - ✅ `Dockerfile` оптимизирован
   - ✅ `.dockerignore` настроен
   - ✅ `requirements.txt` содержит только необходимые зависимости

2. Разверните на Heroku:
   ```bash
   heroku container:push web
   ```

3. Проверьте логи - Heroku покажет размер образа:
   ```bash
   heroku logs --tail
   ```

Если размер превышает 500 МБ, Heroku выдаст ошибку при развертывании.
