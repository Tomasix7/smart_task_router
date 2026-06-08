# Установка Heroku CLI на Windows

## Способ 1: Установка через установщик (рекомендуется)

1. **Скачайте установщик:**
   - Перейдите на: https://devcenter.heroku.com/articles/heroku-cli
   - Или напрямую: https://cli-assets.heroku.com/heroku-x64.exe

2. **Запустите установщик:**
   - Запустите скачанный `.exe` файл
   - Следуйте инструкциям установщика
   - Установщик автоматически добавит Heroku CLI в PATH

3. **Перезапустите PowerShell:**
   - Закройте текущее окно PowerShell
   - Откройте новое окно PowerShell
   - Проверьте установку: `heroku --version`

## Способ 2: Установка через winget (Windows 10/11)

Если у вас установлен Windows Package Manager (winget):

```powershell
winget install Heroku.CLI
```

После установки перезапустите PowerShell.

## Способ 3: Установка через Chocolatey

Если у вас установлен Chocolatey:

```powershell
choco install heroku-cli
```

После установки перезапустите PowerShell.

## Проверка установки

После установки и перезапуска PowerShell выполните:

```powershell
heroku --version
```

Должна отобразиться версия Heroku CLI, например:
```
heroku/8.x.x
```

## Если команда все еще не работает

1. **Проверьте PATH:**
   ```powershell
   $env:Path -split ';' | Select-String -Pattern "heroku"
   ```

2. **Добавьте вручную в PATH (если нужно):**
   - Обычно Heroku CLI устанавливается в: `C:\Program Files\Heroku\bin`
   - Добавьте этот путь в системную переменную PATH через:
     - Панель управления → Система → Дополнительные параметры системы → Переменные среды
     - Или через PowerShell (требуются права администратора):
       ```powershell
       [Environment]::SetEnvironmentVariable("Path", $env:Path + ";C:\Program Files\Heroku\bin", "Machine")
       ```

3. **Перезапустите PowerShell** после изменения PATH

## Альтернатива: Использование через npx (без установки)

Если не хотите устанавливать Heroku CLI, можно использовать через npx (требуется Node.js):

```powershell
npx heroku-cli login
npx heroku-cli container:login
npx heroku-cli container:push web
```

Но это менее удобно, так как нужно добавлять `npx heroku-cli` перед каждой командой.

## После установки

Следуйте инструкциям в `HEROKU_DEPLOY.md` для развертывания приложения.

