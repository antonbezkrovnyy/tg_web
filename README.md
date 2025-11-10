# TG Web – Просмотр и поиск обсуждений Telegram

> Минимальное веб-приложение (FastAPI + статический frontend) для публикации и полнотекстового поиска проанализированных дискуссий из Telegram чатов.

## 🎯 Текущее состояние (MVP slice)

Экосистема:
| Компонент | Роль |
|-----------|------|
| python-tg | Сбор сырых сообщений из Telegram (fetcher) |
| tg_analyzer | Анализ и генерация JSON файлов дискуссий (LLM + постобработка) |
| tg_web | Чтение JSON → импорт в MongoDB → REST API + простая HTML страница |

Мы сейчас реализовали только чтение и отображение: импорт результатов анализатора, фильтрация, пагинация, полнотекстовый поиск (Mongo text index). Без аутентификации, платежей и сложного UI.

## 🔍 Основные функции (реализовано)
* Авто‑импорт дискуссий при старте контейнера (сканирует `/data/<chat>/<date>.json`).
* Ручной ре‑импорт: `POST /api/import` (идемпотентный upsert по стабильному `_id`).
* Стабильный идентификатор: `chat|date|ordinal_index`.
* Список дискуссий с фильтрами и пагинацией.
* Детальный просмотр (включая `expert_comment`, ссылки сообщений, keywords).
* Полнотекстовый поиск (`q`) по `topic`, `summary`, `keywords` (Mongo text index).
* Статистика агрегирования: количество, распределение по приоритету/сложности, диапазон дат.
* Периодический фоновой ре‑импорт (по умолчанию каждые 15 минут) — настройка `REIMPORT_INTERVAL_SECONDS`.

## 🛠 Технологии (текущие)
| Слой | Используется |
|------|--------------|
| Backend | FastAPI (Python 3.11+) |
| БД | MongoDB (коллекция `discussions`) |
| Поиск | Mongo text index (ru) по `topic`, `summary`, `keywords` |
| Frontend | Статические HTML/JS (без React) |
| Контейнеры | Docker Compose (внешняя сеть `tg-infrastructure`) |

## 🧱 Структура данных результатов анализатора
Директория (монтируется как read-only volume в контейнер: `/data`):
```
output/
    ru_python/
        2025-11-01.json
        2025-11-02.json
    another_chat/
        2025-11-01.json
```
Формат файла:
```jsonc
{
    "discussions": [
        {
            "topic": "...",
            "summary": "...",
            "participants": ["nick1", "nick2"],
            "participant_count": 2,
            "message_count": 14,
            "priority": "medium",        // low|medium|high
            "complexity": 3,              // 1..5
            "sentiment": "neutral",      // neutral|positive|negative
            "practical_value": 5,         // 1..10
            "keywords": ["python", "asyncio"],
            "expert_comment": {
                "problem_analysis": "...",
                "common_mistakes": [],
                "best_practices": [],
                "actionable_insights": [],
                "learning_resources": []
            },
            "message_links": ["https://t.me/..."],
            "batch_id": "optional"
        }
    ]
}
```

После импорта документ в Mongo содержит те же поля + служебные:
`_id`, `chat`, `date`, `ordinal_index`, `imported_at`, `source_file`.

## 🚚 Импорт
1. При старте: скан всех файлов → `replace_one(upsert=True)` по `_id`.
2. Ручной повтор: `POST /api/import` возвращает статистику `{inserted, updated, skipped, errors, files_processed}`.
3. Идемпотентность: повтор без изменения файлов влечёт `skipped` или `updated=0`.
4. Фоновый цикл: периодический вызов импорта без блокировки ручных запросов (сериализация через asyncio.Lock).

## 🔌 REST API

| Method | Endpoint | Описание |
|--------|----------|----------|
| GET | `/health` | Простой health-check |
| GET | `/api/discussions` | Список с фильтрами, поиском и пагинацией |
| GET | `/api/discussions/{id}` | Детали одной дискуссии |
| GET | `/api/stats` | Агрегированные метрики |
| GET | `/api/chats` | Список доступных чатов |
| GET | `/api/dates?chat=...` | Список дат (опционально по чату) |
| POST | `/api/import` | Ручной ре‑импорт JSON файлов |

### Параметры `/api/discussions`
| Параметр | Тип | Описание |
|----------|-----|----------|
| `chat` | str | Фильтр по чату |
| `date_from`,`date_to` | str (YYYY-MM-DD) | Диапазон дат |
| `priority` | list[str] | Множественный фильтр приоритетов |
| `complexity_min`,`complexity_max` | int | Диапазон сложности |
| `value_min`,`value_max` | int | Диапазон практической ценности |
| `sentiment` | list[str] | Фильтр по тональности |
| `q` | str | Полнотекстовый поиск |
| `sort_by` | str | date|participants|messages|value|complexity |
| `sort_order` | str | asc|desc (по умолчанию desc) |
| `page` | int | Номер страницы (>=1) |
| `per_page` | int | Размер страницы (1..100) |

### Примеры (PowerShell)
```powershell
Invoke-RestMethod -Uri "http://localhost:8080/health"
Invoke-RestMethod -Uri "http://localhost:8080/api/discussions?page=1&per_page=5"
Invoke-RestMethod -Uri "http://localhost:8080/api/discussions?q=python&priority=high"
Invoke-RestMethod -Method Post -Uri "http://localhost:8080/api/import"
```

### Примеры (curl)
```bash
curl http://localhost:8080/health
curl "http://localhost:8080/api/discussions?page=2&per_page=10&chat=ru_python"
curl "http://localhost:8080/api/discussions?q=asyncio&priority=high&priority=medium"
curl -X POST http://localhost:8080/api/import
```

## � Запуск через Docker
```powershell
Set-Location 'c:\Users\Мой компьютер\Desktop\tg_web'
docker compose up -d --build
```
После старта в логах появится строка вида: `✓ Auto-import discussions: {inserted:..., updated:...}`.
А затем периодические сообщения `⟳ Periodic re-import (900s): {...}`.

## � Планируемая расширенная архитектура (позже)
Отдельные модули аутентификации (JWT), подписки (email/RSS), платежи, React SPA, PostgreSQL / доп. хранилища, аналитика, социальные функции. См. прежний roadmap – сохранён как ориентир.

## 📝 Документация
* Техническое задание: `docs/tech_task/` (актуальный TZ по импорту и чтению).
* OpenAPI: `http://localhost:8080/docs` после запуска.

## 🤝 Contributing
PR приветствуются — соблюдайте соглашения по стилю, типы, docstrings, не добавляйте секреты.

## 📄 License
MIT License — см. `LICENSE`.

## 🔗 Related Projects
* [python-tg](https://github.com/antonbezkrovnyy/python-tg)
* [tg_analyzer](https://github.com/antonbezkrovnyy/tg_analyzer)
* [observability-stack](https://github.com/antonbezkrovnyy/observability-stack)

## 📧 Contact
Anton Bezkrovnyy — [@antonbezkrovnyy](https://github.com/antonbezkrovnyy)

---
> Примечание: Тесты будут добавлены позже (по запросу). Сейчас фокус на быстром просмотре импортированных данных.
> Периодический ре‑импорт можно отключить, установив переменную окружения `REIMPORT_INTERVAL_SECONDS=0` (не рекомендуется для публичного MVP).
