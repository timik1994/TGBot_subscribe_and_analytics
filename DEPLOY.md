# 🚀 Развертывание бота на сервере

## Варианты развертывания

### 1. VPS сервер (рекомендуется)

**Популярные провайдеры:**
- **Timeweb Cloud** (Россия) - от 200₽/мес
- **Selectel** (Россия) - от 300₽/мес  
- **DigitalOcean** - от $6/мес
- **Hetzner** - от €4/мес
- **AWS EC2** - от $5/мес

**Шаги развертывания:**

1. **Подключитесь к серверу по SSH:**
   ```bash
   ssh user@your-server-ip
   ```

2. **Установите Python и зависимости:**
   ```bash
   sudo apt update
   sudo apt install python3 python3-pip git
   ```

3. **Загрузите код на сервер:**
   ```bash
   git clone <ваш-репозиторий> telegram-bot
   cd telegram-bot
   pip3 install -r requirements.txt
   ```

4. **Настройте переменные окружения:**
   ```bash
   nano bot.env
   # Заполните все необходимые данные
   ```

5. **Запустите бота через screen/tmux (чтобы работал в фоне):**
   ```bash
   # Установите screen
   sudo apt install screen
   
   # Создайте сессию
   screen -S telegram-bot
   
   # Запустите бота
   python3 main.py
   
   # Отключитесь от сессии: Ctrl+A, затем D
   # Вернуться: screen -r telegram-bot
   ```

### 2. Systemd сервис (для автозапуска)

Создайте файл `/etc/systemd/system/telegram-bot.service`:

```ini
[Unit]
Description=Telegram Bot Service
After=network.target

[Service]
Type=simple
User=your-username
WorkingDirectory=/home/your-username/telegram-bot
ExecStart=/usr/bin/python3 /home/your-username/telegram-bot/main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Активация:**
```bash
sudo systemctl daemon-reload
sudo systemctl enable telegram-bot
sudo systemctl start telegram-bot
sudo systemctl status telegram-bot
```

### 3. Docker (альтернативный вариант)

Создайте `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "main.py"]
```

**Запуск:**
```bash
docker build -t telegram-bot .
docker run -d --name telegram-bot --restart always telegram-bot
```

### 4. Облачные платформы

#### PythonAnywhere (бесплатный тариф)
- Загрузите код через веб-интерфейс
- Запустите через Tasks (планировщик)
- Ограничение: работает только по расписанию на бесплатном тарифе

#### Heroku
```bash
# Установите Heroku CLI
heroku create your-bot-name
git push heroku main
```

#### Railway.app
- Подключите GitHub репозиторий
- Автоматическое развертывание при push

## 🔄 Обновление кода на сервере

```bash
# Подключитесь к серверу
ssh user@server

# Остановите бота
sudo systemctl stop telegram-bot
# или
screen -r telegram-bot
# Ctrl+C для остановки

# Обновите код
cd telegram-bot
git pull  # или загрузите новые файлы

# Запустите снова
sudo systemctl start telegram-bot
```

## 📊 Мониторинг

**Проверка логов:**
```bash
# Если используете systemd
sudo journalctl -u telegram-bot -f

# Если используете screen
screen -r telegram-bot
```

## ⚠️ Важные моменты

1. **Безопасность:**
   - Не коммитьте `bot.env` в Git
   - Используйте `.gitignore`
   - Ограничьте доступ к серверу по SSH ключам

2. **Производительность:**
   - Один бот не требует много ресурсов
   - Достаточно 512MB RAM и 1 CPU

3. **Резервное копирование:**
   - Регулярно делайте бэкап `bot.env`
   - Храните код в Git репозитории
