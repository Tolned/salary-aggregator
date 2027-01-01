# TA5 Salary Aggregator

Сервис для агрегации статистических данных о зарплатах сотрудников компании по временным промежуткам (`hour`, `day`, `month`). Реализован на Python 3.11 с использованием FastAPI, MongoDB (асинхронный драйвер Motor) и Telegram-бота на базе `aiogram`.

## Структура проекта

```text
salary-aggregator/
├── app/
│   ├── __init__.py
│   ├── aggregation.py   # Алгоритм агрегации выплат и генерации временных меток
│   ├── bot.py           # Telegram-бот на aiogram для обработки JSON-запросов
│   ├── config.py        # Загрузка настроек из переменных окружения (.env)
│   ├── db.py            # Асинхронное подключение к MongoDB через Motor
│   └── main.py          # REST API на FastAPI и Swagger-документация
├── tests/
│   ├── __init__.py
│   ├── test_aggregation.py  # Тесты алгоритма агрегации и граничных случаев
│   └── test_api_and_bot.py  # Тесты FastAPI эндпоинтов, БД и Telegram-бота
├── import_data.py           # Скрипт импорта тестовой коллекции из BSON в MongoDB
├── sample_collection.bson   # Дамп данных для агрегации
├── sample_collection.metadata.json
├── .env.template            # Шаблон переменных окружения
├── pyproject.toml           # Зависимости и настройки линтера/тестов
└── requirements.txt         # Список зависимостей для pip
```

## Установка и настройка

1. **Клонируйте репозиторий и перейдите в папку проекта:**
   ```bash
   git clone https://github.com
   cd salary-aggregator
   ```

2. **Создайте и активируйте виртуальное окружение (Python 3.11+):**
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # Linux/macOS:
   source .venv/bin/activate
   ```

3. **Установите зависимости:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Настройте переменные окружения:**
   Скопируйте `.env.template` в `.env` и укажите актуальные параметры:
   ```env
   MONGO_URL=mongodb://localhost:27017
   DB_NAME=sampleDB
   COLLECTION_NAME=sample_collection
   BOT_TOKEN=ваш_токен_от_BotFather
   ```

5. **Загрузите тестовые данные в MongoDB:**
   ```bash
   python import_data.py
   ```

## Запуск сервисов

### 1. Запуск FastAPI и Swagger-документации
```bash
uvicorn app.main:app --reload
```
Интерактивная документация API (Swagger UI) доступна по адресу: `http://localhost:8000/docs`

### 2. Запуск Telegram-бота
```bash
python -m app.bot
```

## Тестирование и проверка качества кода

Запуск тестов с проверкой покрытия (требование ТЗ — не менее 75%):
```bash
pytest
```

Проверка стиля кода (PEP8) с помощью Ruff:
```bash
ruff check app tests
```

