# Pereval API

API для добавления данных о перевалах.

## Запуск с Docker

1. Скопируйте .env.example в .env и настройте переменные окружения
2. Запустите: `docker-compose up -d`
3. API будет доступно на http://localhost:8000

## Документация

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Основной метод

POST `/submitData` - добавление информации о перевале