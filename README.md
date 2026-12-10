# FDS Admin

FDS Admin формирует отчёт по урокам Fake Dance Studio на основе расписания в Google Calendar. Администратор выбирает период и скачивает Excel-файл, в котором уроки сгруппированы по преподавателям и дням. Для каждого урока указаны время начала и продолжительность.

## Стек

- Python 3.12, FastAPI и Starlette Admin — API и панель администратора.
- PostgreSQL, SQLAlchemy и Alembic — хранение данных и миграции.
- Google Calendar API и aiogoogle — получение расписания.
- XlsxWriter — формирование отчёта в формате XLSX.

## Переменные окружения

Создайте файл `.env` рядом с `pyproject.toml` и заполните его своими значениями.

```dotenv
# Панель администратора
SECRET_KEY=<случайный-ключ-для-подписи-сессий>
SUPERUSER_LOGIN=<логин-администратора>
SUPERUSER_PASSWORD=<пароль-администратора>
TZ_NAME=<часовой-пояс-в-формате-IANA>

# PostgreSQL
DB_HOST=<адрес-сервера-PostgreSQL>
DB_PORT=<номер-порта-PostgreSQL>
POSTGRES_DB=<имя-базы-данных>
POSTGRES_USER=<имя-пользователя-PostgreSQL>
POSTGRES_PASSWORD=<пароль-базы>

# Google Calendar
CALENDAR_ID=<идентификатор-календаря>
GOOGLE_CLIENT_ID=<идентификатор-OAuth-клиента>
GOOGLE_CLIENT_SECRET=<секрет-OAuth-клиента>
```

Необязательная переменная `TZ_NAME` задаёт часовой пояс отчёта. По умолчанию используется `Europe/Moscow`.
