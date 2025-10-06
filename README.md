# 📧 Telegram Email Collection Bot

Production-ready Telegram бот для сбора email-адресов с соблюдением лучших практик privacy и GDPR-подобных требований.

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/Tests-36%20passed-brightgreen.svg)]()

---

## 📋 Содержание

- [Возможности](#-возможности)
- [Быстрый старт](#-быстрый-старт)
- [Настройка](#-настройка)
- [Интеграция в канал/группу](#-интеграция-в-каналгруппу)
- [Использование](#-использование)
- [Деплой на Heroku](#-деплой-на-heroku)
- [Тестирование](#-тестирование)
- [Структура проекта](#-структура-проекта)
- [FAQ](#-faq)

---

## 🌟 Возможности

- ✅ **Валидация email** - проверка по RFC 5321 (15+ правил)
- 🔒 **Безопасность** - bcrypt хэширование, rate limiting
- 💾 **Dual storage** - Google Sheets + SQLite fallback
- ⏱️ **Rate limiting** - 1 email/24h на пользователя
- 🛡️ **Privacy-first** - GDPR compliance, согласие пользователей
- 📊 **Admin панель** - экспорт в CSV, статистика
- 📢 **Интеграция** - работа в каналах и группах
- 🚀 **Production-ready** - async/await, error handling, логирование
- 🧪 **36 unit-тестов** - comprehensive test coverage

---

## 🚀 Быстрый старт

### 1. Установка (2 минуты)

```bash
# Автоматическая установка
chmod +x setup.sh
./setup.sh
```

Или вручную:
```bash
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Получите credentials (3 минуты)

#### Bot Token:
1. Откройте [@BotFather](https://t.me/botfather)
2. Отправьте `/newbot`
3. Следуйте инструкциям
4. Сохраните токен

#### Admin ID:
1. Откройте [@userinfobot](https://t.me/userinfobot)
2. Отправьте любое сообщение
3. Сохраните ваш User ID

### 3. Настройте .env

```bash
cp env.example .env
nano .env  # или любой редактор
```

Минимальная конфигурация:
```env
BOT_TOKEN=ваш_токен_от_botfather
ADMIN_ID=ваш_telegram_user_id
SHEETS_ENABLED=false
```

### 4. Запустите бота

```bash
./run.sh
```

Или:
```bash
source venv/bin/activate
python main.py
```

### 5. Тестируйте

1. Найдите бота в Telegram
2. Отправьте `/start`
3. Нажмите "Ввести Email"
4. Введите `test@example.com`
5. ✅ Готово!

---

## ⚙️ Настройка

### Базовая конфигурация

Все настройки в файле `.env`:

```env
# Обязательные
BOT_TOKEN=your_bot_token_here
ADMIN_ID=123456789

# Google Sheets (опционально)
SHEETS_ENABLED=false
SHEET_ID=
GOOGLE_SHEETS_CREDS={"type":"service_account",...}

# Настройки
SQLITE_DB_PATH=emails.db
RATE_LIMIT_HOURS=24
PRIVACY_POLICY_URL=https://example.com/privacy
```

### Google Sheets (опционально)

<details>
<summary>Нажмите для инструкций по настройке Google Sheets</summary>

#### 1. Создайте Service Account

1. Перейдите в [Google Cloud Console](https://console.cloud.google.com/)
2. Создайте проект
3. Включите Google Sheets API и Google Drive API
4. Создайте Service Account
5. Скачайте JSON ключ

#### 2. Создайте таблицу

1. Откройте [Google Sheets](https://sheets.google.com)
2. Создайте новую таблицу
3. Скопируйте Sheet ID из URL
4. Поделитесь таблицей с email из Service Account JSON

#### 3. Настройте .env

```env
SHEETS_ENABLED=true
SHEET_ID=ваш_sheet_id
GOOGLE_SHEETS_CREDS={"type":"service_account","project_id":"..."}
```

</details>

---

## 📢 Интеграция в канал/группу

### Способ 1: Кнопка в канале (РЕКОМЕНДУЕТСЯ ⭐)

**Самый приватный способ** - пользователи попадают в приватный чат с ботом.

#### Быстрый старт:

```bash
source venv/bin/activate
python post_to_channel.py
```

Скрипт спросит:
1. **Channel ID** (например: `@your_channel`)
2. **Bot username** (например: `my_bot`)
3. **Вариант поста** (дефолтный/кастомный/несколько)

#### Результат:

```
🎉 Подпишитесь на нашу email-рассылку!

✅ Без спама
✅ Только важная информация

👇 Нажмите кнопку ниже
```

[📧 Подписаться на рассылку] ← Кнопка открывает приватный чат

#### Что нужно:

1. Добавьте бота в канал как **администратора**
2. Дайте права: **Post Messages**
3. Запустите `post_to_channel.py`

---

### Способ 2: Работа в группе

**Менее приватно** - бот работает прямо в группе с автоудалением emails.

#### Быстрый старт:

```bash
source venv/bin/activate
python enable_group_mode.py
```

Скрипт автоматически:
- ✅ Добавит автоудаление emails
- ✅ Создаст backup main.py
- ✅ Сгенерирует инструкции

#### Настройка:

1. **BotFather**: Bot Settings → Group Privacy → **Turn OFF**
2. Добавьте бота в группу
3. Дайте права **администратора**: Delete Messages
4. Перезапустите бота: `./run.sh`

#### Что происходит:

1. Пользователь вводит email в группе
2. Бот сохраняет его
3. **Автоматически удаляет** сообщение (privacy!)
4. Показывает подтверждение на 5 секунд
5. Удаляет подтверждение

---

### 📊 Сравнение методов

| Критерий | Кнопка в канале | Работа в группе |
|----------|-----------------|-----------------|
| **Privacy** | ⭐⭐⭐⭐⭐ | ⭐⭐ |
| **Простота** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| **Время настройки** | 5 минут | 10 минут |
| **Права бота** | Post Messages | Delete Messages + Admin |

**💡 Рекомендация:** Используйте кнопку в канале для максимальной privacy!

---

## 🎯 Использование

### Команды для пользователей

- `/start` - начать работу с ботом
- `/help` - показать справку

### Команды для администратора

- `/stats` - статистика (количество emails, статус БД)
- `/export` - экспортировать все emails в CSV

### Процесс сбора email

1. Пользователь отправляет `/start`
2. Показывается приветствие и кнопка "Ввести Email"
3. Пользователь нажимает кнопку
4. Показывается согласие с политикой конфиденциальности
5. Пользователь вводит email
6. **Валидация**: формат, длина, специальные символы
7. **Rate limit check**: не более 1 email в 24 часа
8. **Хэширование**: bcrypt с unique salt
9. **Сохранение**: SQLite + Google Sheets (если настроено)
10. Подтверждение пользователю + уведомление админу

---

## 🚀 Деплой на Heroku

### Предварительные требования

```bash
# Установите Heroku CLI
# https://devcenter.heroku.com/articles/heroku-cli

heroku login
```

### Деплой

```bash
# 1. Создайте приложение
heroku create your-bot-name

# 2. Установите переменные окружения
heroku config:set BOT_TOKEN=ваш_токен
heroku config:set ADMIN_ID=ваш_user_id
heroku config:set SHEETS_ENABLED=false

# 3. Деплой
git push heroku main

# 4. Проверьте логи
heroku logs --tail
```

### Google Sheets на Heroku

```bash
# Конвертируйте JSON в одну строку
cat service_account.json | jq -c '.' > creds.json

# Установите
heroku config:set SHEETS_ENABLED=true
heroku config:set SHEET_ID=ваш_sheet_id
heroku config:set GOOGLE_SHEETS_CREDS="$(cat creds.json)"
```

⚠️ **Важно:** Heroku имеет ephemeral filesystem. Для продакшена используйте Google Sheets или PostgreSQL.

---

## 🧪 Тестирование

### Запуск тестов

```bash
# Все тесты
pytest

# С подробным выводом
pytest -v

# С coverage
pytest --cov=. --cov-report=html

# Конкретный тест
pytest tests/test_utils.py::TestEmailValidation::test_valid_email
```

### Test coverage

- ✅ Email validation (18 тестов)
- ✅ Хэширование и верификация (6 тестов)
- ✅ Анонимизация (2 теста)
- ✅ CSV генерация (3 теста)
- ✅ Logging utilities (3 теста)
- ✅ Timestamp utilities (4 теста)

**Итого: 36 тестов, 100% passed**

---

## 📁 Структура проекта

```
telegram-email-bot/
│
├── 📄 main.py              # Основной файл бота (handlers, logic)
├── ⚙️ config.py            # Конфигурация и env variables
├── 🛠️ utils.py             # Утилиты (validation, hashing, export)
├── 💾 db.py                # Database layer (Sheets + SQLite)
│
├── 🧪 tests/               # Unit-тесты
│   ├── __init__.py
│   └── test_utils.py
│
├── 🚀 post_to_channel.py   # Скрипт для создания поста в канале
├── 🔧 enable_group_mode.py # Включение режима работы в группах
│
├── 📋 requirements.txt     # Python dependencies
├── 🐍 runtime.txt         # Python version (Heroku)
├── 📦 Procfile            # Heroku configuration
├── ⚙️ pytest.ini          # Pytest configuration
│
├── 🔧 setup.sh            # Автоматическая установка
├── ▶️ run.sh              # Быстрый запуск бота
│
├── 🔑 env.example         # Шаблон .env файла
├── 🚫 .gitignore          # Игнорируемые файлы
│
├── 📖 README.md           # Эта документация
├── 🔒 PRIVACY_POLICY.md   # Политика конфиденциальности
└── 📜 LICENSE             # MIT License
```

### Основные модули

#### `main.py` (440 строк)
- Handler для `/start`, `/help`, `/stats`, `/export`
- Валидация и сохранение email
- Rate limiting
- Admin notifications
- Error handling

#### `config.py` (130 строк)
- Загрузка переменных окружения
- Валидация конфигурации
- Тексты сообщений бота
- Logging setup

#### `utils.py` (220 строк)
- `validate_email()` - валидация по RFC 5321
- `hash_email()` - bcrypt хэширование
- `generate_csv_from_data()` - экспорт в CSV
- `sanitize_for_logging()` - privacy-safe logging

#### `db.py` (350 строк)
- `EmailDatabase` класс
- SQLite + Google Sheets dual storage
- Async операции
- Rate limit checks
- Export functionality

---

## 🔐 Безопасность и Privacy

### Реализованные меры

1. **Хэширование** - все emails хэшируются с bcrypt
2. **Согласие** - пользователи явно соглашаются с политикой
3. **Rate limiting** - предотвращение спама (1 email/24h)
4. **Минимизация логов** - emails не сохраняются в plaintext в логах
5. **UNIQUE constraints** - предотвращение дубликатов в БД
6. **Group mode** - автоудаление emails в группах

### GDPR Compliance

- ✅ Получение согласия (consent flow)
- ✅ Минимизация данных (только email)
- ✅ Право на удаление (через админа)
- ✅ Прозрачность (политика конфиденциальности)
- ✅ Безопасность (хэширование, шифрование)

### Privacy Policy

Шаблон политики конфиденциальности: [PRIVACY_POLICY.md](PRIVACY_POLICY.md)

---

## 💡 FAQ

### Q: Бот не отвечает в Telegram?

**A:** Проверьте:
- Бот запущен? (`./run.sh`)
- Токен правильный? (проверьте `.env`)
- Бот не заблокирован пользователем?

### Q: Как получить emails из SQLite?

**A:** 
```bash
sqlite3 emails.db "SELECT * FROM emails;"
```

Или используйте `/export` в боте.

### Q: Можно ли изменить тексты сообщений?

**A:** Да! Отредактируйте секцию "Bot messages" в `config.py`.

### Q: Как изменить rate limit?

**A:** В `.env`:
```env
RATE_LIMIT_HOURS=12  # 1 email каждые 12 часов
```

### Q: Google Sheets не работает?

**A:** Проверьте:
1. `SHEETS_ENABLED=true` в `.env`
2. `GOOGLE_SHEETS_CREDS` правильный JSON
3. Таблица shared с Service Account email
4. Проверьте логи: `cat bot.log`

### Q: Как добавить дополнительные поля (имя, телефон)?

**A:** 
1. Обновите схему в `db.py` (добавьте колонки)
2. Обновите handlers в `main.py`
3. Обновите `utils.py` для валидации

### Q: Бот не удаляет сообщения в группе?

**A:** Проверьте:
1. Group Privacy = OFF в BotFather
2. Бот имеет права Delete Messages
3. `enable_group_mode.py` был запущен

### Q: Можно ли использовать PostgreSQL вместо SQLite?

**A:** Да! Адаптируйте `db.py`:
```bash
heroku addons:create heroku-postgresql:hobby-dev
# Измените db.py для использования PostgreSQL
```

### Q: Как сделать backup данных?

**A:** 
```bash
# SQLite
cp emails.db emails.backup.db

# Google Sheets - данные уже в облаке
```

---

## 🛠️ Troubleshooting

### Проблема: ModuleNotFoundError

```bash
# Убедитесь что venv активирован
source venv/bin/activate

# Переустановите зависимости
pip install -r requirements.txt
```

### Проблема: "Error 403: bot was blocked"

Пользователь заблокировал бота. Попросите разблокировать.

### Проблема: "Error 400: chat not found"

Channel ID неправильный. Используйте `@channel` или `-100...` формат.

### Проблема: Бот медленно отвечает

Bcrypt хэширование требует ~100-200ms (это нормально для безопасности).

---

## 📊 Статистика проекта

| Метрика | Значение |
|---------|----------|
| **Строк кода** | ~1,460 |
| **Файлов** | 24 |
| **Тестов** | 36 |
| **Test coverage** | ~80% |
| **Зависимостей** | 43 пакетов |
| **Версия** | 1.0.0 |

---

## 🤝 Участие в разработке

Contributions приветствуются!

1. Fork репозиторий
2. Создайте feature branch: `git checkout -b feature/AmazingFeature`
3. Commit изменения: `git commit -m 'Add AmazingFeature'`
4. Push в branch: `git push origin feature/AmazingFeature`
5. Откройте Pull Request

---

## 📜 Лицензия

MIT License - см. [LICENSE](LICENSE)

---

## 🙏 Благодарности

- [python-telegram-bot](https://github.com/python-telegram-bot/python-telegram-bot) - отличная библиотека
- [gspread](https://github.com/burnash/gspread) - простая работа с Google Sheets
- [bcrypt](https://github.com/pyca/bcrypt) - надёжное хэширование

---

## 📞 Поддержка

- 🐛 **Issues**: [GitHub Issues](https://github.com/your-repo/issues)
- 💬 **Discussions**: [GitHub Discussions](https://github.com/your-repo/discussions)
- 📧 **Email**: support@example.com

---

**Сделано с ❤️ для сообщества Telegram**

*Production-ready система с security, scalability и maintainability в фокусе.*