"""Точка входа для обратной совместимости: `uvicorn starter:app`.

Сам сервис разделён на модули в пакете `app/`:
    config.py       — настройки
    exceptions.py   — доменные исключения
    schemas.py      — Pydantic-схемы, статусы и правила переходов
    repository.py   — хранилище тикетов в памяти
    service.py      — бизнес-логика
    dependencies.py — FastAPI-зависимости
    api.py          — эндпоинты и обработчики ошибок
"""

from app.api import app

__all__ = ["app"]
