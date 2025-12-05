# Команды Heroku CLI для развертывания (CMD)

Если в PowerShell команда `heroku` не работает, используйте обычную командную строку (CMD).

## Все команды для развертывания

### 1. Вход в Heroku
```cmd
heroku login
```

### 2. Вход в Container Registry
```cmd
heroku container:login
```

### 3. Создание приложения
```cmd
heroku create your-app-name
```

### 4. Настройка переменных окружения
```cmd
heroku config:set TELEGRAM_BOT_TOKEN=your_bot_token
heroku config:set WEBHOOK_URL=https://your-app-name.herokuapp.com
heroku config:set WEBHOOK_PATH=/webhook
heroku config:set WEBHOOK_SECRET=your_secret_token
heroku config:set db_password_task_router=your_mongodb_password
heroku config:set GOOGLE_API_KEY=your_google_api_key
```

### 5. Развертывание Docker контейнера
```cmd
cd h:\apps\smart_task_router
heroku container:push web
heroku container:release web
heroku ps:scale web=1
```

### 6. Проверка работы
```cmd
heroku logs --tail
heroku ps
heroku open
```

### 7. Обновление приложения
```cmd
heroku container:push web
heroku container:release web
heroku restart
```

### 8. Полезные команды
```cmd
# Просмотр всех переменных окружения
heroku config

# Просмотр конкретной переменной
heroku config:get WEBHOOK_URL

# Просмотр логов
heroku logs --tail

# Статус приложения
heroku ps

# Перезапуск приложения
heroku restart

# Удаление переменной окружения
heroku config:unset VARIABLE_NAME
```

## Полная последовательность развертывания

```cmd
REM 1. Войдите в Heroku
heroku login

REM 2. Войдите в Container Registry
heroku container:login

REM 3. Перейдите в директорию проекта
cd h:\apps\smart_task_router

REM 4. Создайте приложение (если еще не создано)
heroku create your-app-name

REM 5. Установите переменные окружения
heroku config:set TELEGRAM_BOT_TOKEN=your_bot_token
heroku config:set WEBHOOK_URL=https://your-app-name.herokuapp.com
heroku config:set db_password_task_router=your_mongodb_password
heroku config:set GOOGLE_API_KEY=your_google_api_key

REM 6. Разверните контейнер
heroku container:push web
heroku container:release web
heroku ps:scale web=1

REM 7. Проверьте логи
heroku logs --tail
```

## Примечания

- Все команды работают одинаково в CMD и PowerShell
- Если в PowerShell `heroku` не работает, просто используйте CMD
- Убедитесь, что вы находитесь в директории проекта при выполнении `heroku container:push web`
