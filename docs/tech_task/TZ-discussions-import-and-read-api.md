# TZ: Импорт обсуждений из анализатора и API чтения

## Business Goal / Цель
Предоставить веб-сервису (`tg_web`) доступ к результатам работы анализатора обсуждений Telegram (JSON файлы в каталоге `/data/{chat}/{date}.json`), обеспечив:
1. Автоматический импорт при старте сервиса (идемпотентный upsert).
2. Ручной триггер ре-импорта через эндпоинт.
3. Чтение и фильтрацию обсуждений из MongoDB вместо прямого доступа к файлам.
4. Текстовый поиск по теме, краткому описанию и ключевым словам.
5. Простые страницы списка и детали обсуждения во фронтенде.

## Functional Requirements / Функциональные требования
- Авто-импорт всех JSON файлов при запуске приложения.
- Ручной импорт: POST `/api/import` инициирует повторный скан и upsert.
- Обновление (upsert) при перезаписи исходного файла анализатором (overwrite).
- Генерация стабильного `_id` для документа обсуждения.
- Хранение нормализованных полей обсуждения (без полного raw JSON).
- Добавление служебных полей: `imported_at`, `source_file`, `batch_id` (batch_id может быть null, если нет информации).
- Текстовый поиск по полям: `topic`, `summary`, `keywords` (Mongo text index).
- API эндпоинты (read-only):
  - `GET /api/discussions` — список + фильтры + пагинация + опциональный параметр текстового поиска `q`.
  - `GET /api/discussions/{id}` — детали обсуждения.
  - `GET /api/stats` — агрегированная статистика.
  - `GET /api/chats` — список чатов.
  - `GET /api/dates?chat=...` — даты.
  - `POST /api/import` — ручной импорт (возвращает количество вставленных/обновлённых).
- Фронтенд страницы:
  - Список обсуждений (таблица) с базовыми полями.
  - Детальная страница (topic, summary, expert_comment, learning_resources как список ссылок).
- Отсутствует авторизация (пока read-only публично).
- Обработка отсутствующего обсуждения: 404 JSON `{"detail": "Discussion not found"}`.

## Non-Functional Requirements / Нефункциональные
- Идемпотентность: повторный импорт не создаёт дубликаты.
- Производительность: для MVP можно без доп. индексирования кроме текстового; при росте данных — добавить индексы.
- Логирование: базовое логирование событий импорта (количества, ошибки парсинга).
- Расширяемость: возможность добавить планировщик периодического импорта (watch /data) позже.

## Data Source / Источник данных
Каталог смонтирован в контейнер `tg_web` как `/data` (read-only), структура:
```
/data/{chat}/{date}.json
```
Каждый файл содержит JSON со списком `discussions` и метаданными (анализатор).

## MongoDB Schema / Схема MongoDB (предложение)
Коллекция: `discussions`

Документ обсуждения:
```
{
  _id: <stable string>,                  // стабильный идентификатор
  chat: <str>,                           // имя чата
  date: <str>,                           // YYYY-MM-DD (имя файла)
  ordinal_index: <int>,                  // индекс обсуждения внутри файла (0..n-1)
  topic: <str>,
  summary: <str>,
  participants: <list[str]>,
  participant_count: <int>,
  message_count: <int>,
  priority: <str>,                       // medium/high/low
  complexity: <int>,                     // 1..5
  sentiment: <str>,                      // e.g. neutral/positive/negative
  practical_value: <int>,                // 1..10
  keywords: <list[str]>,
  expert_comment: {
    problem_analysis: <str>,
    common_mistakes: <list[str]>,
    best_practices: <list[str]>,
    actionable_insights: <list[str]>,
    learning_resources: <list[str]>
  },
  message_links: <list[str]>,
  imported_at: <datetime UTC>,
  source_file: <str>,                    // относительный путь вида chat/date.json
  batch_id: <str|null>                   // резерв для будущего (может отсутствовать)
}
```

### Стабильный _id (алгоритм)
`_id = sha256(f"{chat}|{date}|{ordinal_index}|{topic}" )[:32]`
Причина добавления `topic`: если анализатор перестроит порядок обсуждений и их индексация изменится, идентификатор останется прежним для совпадающего набора `(chat,date,ordinal_index,topic)` — при сильных изменениях будет создан новый документ (что приемлемо). Альтернатива: брать только `(chat,date,ordinal_index)` — более простой путь. Для MVP предлагаем упрощённый вариант без topic, чтобы не плодить новые записи при корректном overwrite: `_id = f"{chat}|{date}|{ordinal_index}"`.

### Индексы (MVP)
- `_id` (по умолчанию уникальный).
- Текстовый индекс: `{ topic: "text", summary: "text", keywords: "text" }`.
- (Опционально позже) compound индекс `{ chat: 1, date: 1 }`.

## API Design / Дизайн API

### GET /api/discussions
Параметры:
- `chat` (str, optional)
- `date_from`, `date_to` (YYYY-MM-DD, optional)
- `priority` (list[str])
- `complexity_min`, `complexity_max`
- `value_min`, `value_max`
- `sentiment` (list[str])
- `q` (str, текстовый поиск, optional)
- `sort_by` (date|participants|messages|value|complexity)
- `sort_order` (asc|desc)
- `page`, `per_page`

Ответ: JSON с полями `total`, `page`, `per_page`, `discussions` (массив summary моделей).

### GET /api/discussions/{id}
Возвращает детали обсуждения или 404.

### GET /api/stats
Агрегации:
- total_discussions
- total_chats
- date_range {from,to}
- by_priority (map)
- by_complexity (map)
- avg_participants
- avg_messages
- avg_practical_value

### GET /api/chats
Список чатов.

### GET /api/dates?chat=...
Список дат (опционально фильтр по чату).

### POST /api/import
Триггер ре-импорта. Ответ:
```
{
  "inserted": <int>,
  "updated": <int>,
  "skipped": <int>,
  "errors": <int>,
  "files_processed": <int>
}
```

## Implementation Plan / План реализации
1. Реализация импорта: скан `/data`, парсинг JSON, нормализация, upsert.
2. Авто-импорт: вызов функции импорта в lifespan startup.
3. Ручной импорт: эндпоинт POST `/api/import`.
4. Репозиторий / сервис для чтения из Mongo (замена `DiscussionLoader`).
5. Модификация роутов: использовать Mongo запросы (фильтрация, пагинация, сортировка, поиск).
6. Агрегации для `/api/stats` через Mongo агрег pipeline.
7. Создание текстового индекса при старте (ensure_index).
8. Обновление фронтенда: JS запросы к API (лист + деталь).
9. Тесты: импорт идемпотентен; фильтры; detail 404; stats.
10. README обновление (секция об импорте).
11. (Опционально) Фонова задача периодического ре-импорта.

## Edge Cases / Граничные случаи
- Файл JSON повреждён → лог ошибки, счётчик `errors`, пропуск.
- Пустой `discussions` массив → импортирует 0, файл считается обработанным.
- Повторный импорт без изменений → все `skipped` (или `updated=0`).
- Файл удалён из `/data` → запись в БД не удаляем на MVP этапе.
- Большое количество обсуждений → пагинация обязательна.
- Поля отсутствуют (например, `learning_resources`) → использовать пустой список по умолчанию.

## Assumptions / Допущения
- Используем одну коллекцию `discussions` (упрощение для MVP). Если потребуется хранить метаданные файла — будет отдельная коллекция позже.
- Храним все основные поля (не исключаем participants/message_links/learning_resources), чтобы не ломать будущие UI сценарии.
- batch_id пока отсутствует в исходных данных — заполняем `null`.
- Текстовый поиск реализован через `$text` без ранжирования по score (score можно добавить позже).

## Open Questions / Открытые вопросы для подтверждения
1. Подтвердить выбор _id формата (упрощённый `chat|date|ordinal_index` или вариант с хэшем). Предлагаю простой.
2. Нужно ли сразу удалять записи при удалении файла из `/data`? (Предлагаю пока нет.)
3. Нужна ли сортировка по `practical_value` и `complexity` (уже в ТЗ, подтверждение)?
4. Формат поля `sentiment` — допустимые значения? (Оставляем как строку без ограничений сейчас.)

## Status / Статус
- [x] In Progress (ТЗ создано)
- [ ] Implemented
- [ ] Tested

## Change Log
- 2025-11-10: Первичная версия ТЗ на основе требований пользователя.
