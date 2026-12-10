# Water Delivery Telegram Bot

Бот принимает заявки на доставку питьевой воды и уведомляет операторов.

## Локальный запуск

```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
copy .env.example .env
# заполнить BOT_TOKEN и ADMIN_IDS
python -m app --check-config
python -m app
```

## 24/7

### Docker
```bash
docker compose up -d --build
```
Сервис использует `restart: unless-stopped`, а база сохраняется в `./data`.

### systemd
Скопировать `water-bot.service` в `/etc/systemd/system/`, установить проект в `/opt/water-bot`, затем:
```bash
sudo systemctl daemon-reload
sudo systemctl enable --now water-bot
```

Перед запуском реального бота создайте токен через [@BotFather](https://t.me/BotFather), впишите Telegram ID операторов и выполните тестовый заказ.
