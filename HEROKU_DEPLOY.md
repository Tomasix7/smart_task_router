# Развертывание на Heroku (Docker Container)

Это приложение развертывается как **Docker контейнер** на Heroku.

## Подготовка

1. Установите Heroku CLI: https://devcenter.heroku.com/articles/heroku-cli

2. **Выберите терминал:**
   - **CMD (рекомендуется на Windows)**: Откройте обычную командную строку (cmd.exe)
   - **PowerShell**: Если команда `heroku` не работает, используйте CMD или обновите PATH (см. ниже)

3. Войдите в Heroku:
```bash
heroku login
```

4. Войдите в Heroku Container Registry:
```bash
heroku container:login
```

5. Создайте новое приложение:
```bash
heroku create your-app-name
```

**Примечание:** Все команды Heroku CLI одинаковы в CMD и PowerShell. Если в PowerShell команда `heroku` не работает, используйте обычную командную строку (CMD).

## Настройка переменных окружения

Установите необходимые переменные окружения в Heroku:

```bash
# Токен Telegram бота (обязательно)
heroku config:set TELEGRAM_BOT_TOKEN=your_bot_token

# URL вашего приложения на Heroku (обязательно для webhook)
heroku config:set WEBHOOK_URL=https://your-app-name.herokuapp.com

# Путь для webhook (опционально, по умолчанию /webhook)
heroku config:set WEBHOOK_PATH=/webhook

# Секретный токен для webhook (опционально, для безопасности)
heroku config:set WEBHOOK_SECRET=your_secret_token

# MongoDB пароль (обязательно)
heroku config:set db_password_task_router=your_mongodb_password

# Google API ключ (обязательно)
heroku config:set GOOGLE_API_KEY=your_google_api_key
```

**Важно:** Heroku автоматически устанавливает переменную `PORT`, поэтому её указывать не нужно.

## Подготовка файлов

Убедитесь, что у вас есть следующие файлы:

- ✅ `Dockerfile` - для сборки Docker образа
- ✅ `.dockerignore` - для исключения ненужных файлов
- ✅ `Procfile` - для Heroku (уже создан)
- ✅ `requirements.txt` - зависимости Python

**Примечание:** `Procfile` все еще нужен для Heroku, даже при использовании Docker контейнеров.

## Развертывание Docker контейнера

1. Убедитесь, что вы находитесь в корне проекта:
```bash
cd h:\apps\smart_task_router
```

2. Разверните Docker контейнер:
```bash
heroku container:push web
```

Эта команда:
- Соберет Docker образ из `Dockerfile`
- Отправит образ в Heroku Container Registry
- Покажет размер образа (должен быть < 500 МБ)

3. Освободите контейнер (запустите приложение):
```bash
heroku container:release web
```

4. Запустите приложение:
```bash
heroku ps:scale web=1
```

## Проверка работы

1. Проверьте логи:
```bash
heroku logs --tail
```

2. Проверьте статус приложения:
```bash
heroku ps
```

3. Откройте приложение в браузере:
```bash
heroku open
```

## Обновление приложения

После внесения изменений в код или `Dockerfile`:

1. Пересоберите и отправьте образ:
```bash
heroku container:push web
```

2. Освободите новый образ:
```bash
heroku container:release web
```

3. (Опционально) Перезапустите приложение:
```bash
heroku restart
```

**Примечание:** При изменении только переменных окружения перезапуск не требуется, но можно выполнить:
```bash
heroku restart
```

## Важные замечания

### Режимы работы
- **Webhook режим**: Приложение автоматически переключается в webhook режим, если установлена переменная `WEBHOOK_URL`
- **Polling режим**: Если `WEBHOOK_URL` не установлена, используется polling режим (для локальной разработки)

### Docker и Heroku
- **Размер образа**: Heroku имеет ограничение в 500 МБ на размер Docker образа. Текущий образ ~216 МБ (в пределах лимита)
- **Порт**: Heroku автоматически устанавливает переменную `PORT`, приложение использует её автоматически
- **Сборка**: Heroku собирает образ автоматически при выполнении `heroku container:push web`
- **Логи**: Используйте `heroku logs --tail` для просмотра логов в реальном времени

### Проверка размера образа
Перед развертыванием можно проверить размер образа локально:
```bash
docker build -t smart-task-router .
docker images smart-task-router
```

Важно: Для Heroku важен **CONTENT SIZE**, который должен быть < 500 МБ.

## Решение проблем

### Бот не отвечает
1. Проверьте логи: `heroku logs --tail`
2. Убедитесь, что `WEBHOOK_URL` установлен правильно
3. Проверьте, что webhook установлен: `https://api.telegram.org/bot<TOKEN>/getWebhookInfo`

### Ошибки при развертывании

#### Размер образа превышает 500 МБ
Если при `heroku container:push web` появляется ошибка о превышении размера:
1. Проверьте размер образа локально: `docker images smart-task-router`
2. Убедитесь, что `Dockerfile` использует multi-stage build
3. Проверьте `.dockerignore` - исключены ли все ненужные файлы
4. См. `HEROKU_SIZE_OPTIMIZATION.md` для дополнительных оптимизаций

#### Ошибки сборки образа
1. Убедитесь, что `Dockerfile` корректен
2. Проверьте, что все зависимости указаны в `requirements.txt`
3. Проверьте логи сборки: `heroku logs --tail`

#### Контейнер не запускается
1. Проверьте логи: `heroku logs --tail`
2. Убедитесь, что все переменные окружения установлены: `heroku config`
3. Проверьте статус: `heroku ps`
4. Убедитесь, что `Procfile` содержит правильную команду

#### Webhook не работает
1. Проверьте, что `WEBHOOK_URL` установлен правильно: `heroku config:get WEBHOOK_URL`
2. Проверьте логи: `heroku logs --tail`
3. Проверьте статус webhook: `https://api.telegram.org/bot<TOKEN>/getWebhookInfo`

### Проблемы с PowerShell

Если в PowerShell команда `heroku` не работает, но в CMD работает:

**Решение 1: Используйте CMD**
- Откройте обычную командную строку (cmd.exe)
- Все команды Heroku CLI работают одинаково в CMD и PowerShell

**Решение 2: Обновите PATH в PowerShell**
```powershell
# Обновите PATH в текущей сессии PowerShell
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")

# Проверьте
heroku --version
```

**Решение 3: Найдите путь установки Heroku и добавьте вручную**
```powershell
# Обычно Heroku устанавливается в:
$env:Path += ";C:\Program Files\Heroku\bin"
heroku --version
```
