# TZ: Web Dashboard для Telegram Analyzer

**Дата**: 2025-11-08  
**Статус**: In Progress  
**Цель**: Создать веб-интерфейс для просмотра и фильтрации результатов анализа Telegram чатов

---

## 🎯 Бизнес-цель

Предоставить удобный веб-интерфейс для просмотра результатов анализа дискуссий из Telegram чатов с возможностью фильтрации, сортировки и детального изучения экспертных комментариев.

---

## 📋 Функциональные требования

### MVP (Minimum Viable Product)

#### 1. Список дискуссий
- ✅ Отображение всех дискуссий из всех дат и чатов
- ✅ Карточки с ключевой информацией:
  - Topic (название дискуссии)
  - Priority badge (high/medium/low с цветами)
  - Complexity (1-5, визуально)
  - Practical value (1-10, прогресс-бар)
  - Количество участников и сообщений
  - Дата и чат
- ✅ Pагинация (10-20 дискуссий на страницу)

#### 2. Фильтрация
- ✅ По priority: high / medium / low (checkbox)
- ✅ По complexity: 1-5 (slider или checkbox)
- ✅ По practical_value: диапазон 1-10 (range slider)
- ✅ По sentiment: positive / negative / neutral / mixed (checkbox)
- ✅ По чату (dropdown)
- ✅ По дате (date range picker)
- ✅ Кнопка "Сбросить фильтры"

#### 3. Сортировка
- ✅ По дате (новые/старые)
- ✅ По количеству участников (больше/меньше)
- ✅ По количеству сообщений (больше/меньше)
- ✅ По practical_value (выше/ниже)
- ✅ По complexity (сложнее/проще)

#### 4. Детальный просмотр
При клике на дискуссию открывается модальное окно / отдельная страница с:
- ✅ Полная информация (topic, summary, keywords)
- ✅ Метрики (priority, complexity, sentiment, practical_value)
- ✅ Участники (список имен)
- ✅ **Structured Expert Comment** (5 разделов):
  1. **Problem Analysis** - анализ проблемы
  2. **Common Mistakes** - частые ошибки (список)
  3. **Best Practices** - лучшие практики (список)
  4. **Actionable Insights** - практические советы (список)
  5. **Learning Resources** - ресурсы для изучения (ссылки)
- ✅ Ссылки на сообщения в Telegram (clickable)

### Опционально (Phase 2)
- ⏳ Статистика (графики, charts)
- ⏳ Поиск по keywords
- ⏳ Export (JSON, CSV)
- ⏳ Темная тема

---

## 🛠 Технические решения

### Архитектура
- **Тип**: Monorepo в `tg_web/`
- **Backend**: FastAPI (Python 3.11+)
- **Frontend**: Simple HTML/CSS/Vanilla JS
- **Deployment**: Отдельный Docker Compose

### Стек технологий

#### Backend
- **Framework**: FastAPI 0.104+
- **Validation**: Pydantic 2.x (переиспользовать модели из tg_analyzer)
- **CORS**: для локальной разработки
- **Static files**: FastAPI StaticFiles для frontend

#### Frontend
- **HTML5**: Semantic markup
- **CSS**: Bootstrap 5.3+ (минималистичный дизайн)
- **JavaScript**: Vanilla JS (ES6+), Fetch API
- **Icons**: Bootstrap Icons или Font Awesome

#### Docker
- **Base image**: python:3.11-slim
- **Volume**: Shared volume с tg_analyzer для чтения output/
- **Port**: 8080 (web server)

---

## 📁 Структура проекта

```
tg_web/
├── backend/
│   ├── __init__.py
│   ├── main.py              # FastAPI app
│   ├── api/
│   │   ├── __init__.py
│   │   ├── discussions.py   # Endpoints для дискуссий
│   │   └── stats.py         # Endpoints для статистики
│   ├── models/              # Pydantic models (link from tg_analyzer)
│   │   └── __init__.py
│   ├── services/
│   │   ├── __init__.py
│   │   └── discussion_loader.py  # Чтение JSON файлов
│   └── config.py            # Конфигурация (пути к данным)
├── frontend/
│   ├── index.html           # Главная страница
│   ├── css/
│   │   └── style.css        # Кастомные стили
│   └── js/
│       ├── app.js           # Main JS logic
│       ├── api.js           # API calls
│       └── ui.js            # UI rendering
├── Dockerfile
├── docker-compose.yml       # Отдельный compose для web
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🔌 API Design

### Base URL
```
http://localhost:8080/api
```

### Endpoints

#### 1. GET `/discussions`
Получить список дискуссий с фильтрацией и сортировкой

**Query Parameters:**
- `chat` (optional): string - фильтр по чату
- `date_from` (optional): string (YYYY-MM-DD) - начало периода
- `date_to` (optional): string (YYYY-MM-DD) - конец периода
- `priority` (optional): string[] - high, medium, low
- `complexity_min` (optional): int (1-5)
- `complexity_max` (optional): int (1-5)
- `value_min` (optional): int (1-10)
- `value_max` (optional): int (1-10)
- `sentiment` (optional): string[] - positive, negative, neutral, mixed
- `sort_by` (optional): string - date, participants, messages, value, complexity
- `sort_order` (optional): string - asc, desc
- `page` (optional): int - номер страницы (default: 1)
- `per_page` (optional): int - элементов на страницу (default: 20)

**Response:**
```json
{
  "total": 4,
  "page": 1,
  "per_page": 20,
  "discussions": [
    {
      "id": "ru_python_2025-11-07_0",
      "topic": "Сравнение использования глобалов и синглтонов в Python",
      "chat": "ru_python",
      "date": "2025-11-07",
      "priority": "high",
      "complexity": 3,
      "sentiment": "neutral",
      "practical_value": 7,
      "participant_count": 7,
      "message_count": 25,
      "keywords": ["глобалы", "синглтон", "Python"]
    }
  ]
}
```

#### 2. GET `/discussions/{discussion_id}`
Получить полную информацию о дискуссии

**Response:**
```json
{
  "id": "ru_python_2025-11-07_0",
  "topic": "...",
  "summary": "...",
  "keywords": ["..."],
  "participants": ["Владимир", "lightmanLP", ...],
  "chat": "ru_python",
  "date": "2025-11-07",
  "priority": "high",
  "complexity": 3,
  "sentiment": "neutral",
  "practical_value": 7,
  "participant_count": 7,
  "message_count": 25,
  "expert_comment": {
    "problem_analysis": "...",
    "common_mistakes": ["...", "..."],
    "best_practices": ["...", "..."],
    "actionable_insights": ["...", "..."],
    "learning_resources": ["https://...", "..."]
  },
  "message_links": ["https://t.me/ru_python/2641549", ...]
}
```

#### 3. GET `/stats`
Получить общую статистику

**Response:**
```json
{
  "total_discussions": 4,
  "total_chats": 1,
  "date_range": {
    "from": "2025-11-05",
    "to": "2025-11-07"
  },
  "by_priority": {
    "high": 2,
    "medium": 1,
    "low": 1
  },
  "by_complexity": {
    "1": 0,
    "2": 1,
    "3": 3,
    "4": 0,
    "5": 0
  },
  "avg_participants": 3.75,
  "avg_messages": 8.5,
  "avg_practical_value": 6.5
}
```

#### 4. GET `/chats`
Получить список доступных чатов

**Response:**
```json
{
  "chats": ["ru_python", "pythonstepikchat"]
}
```

#### 5. GET `/dates`
Получить список доступных дат

**Response:**
```json
{
  "dates": ["2025-11-05", "2025-11-06", "2025-11-07"]
}
```

---

## 🎨 UI/UX Design

### Layout

```
┌─────────────────────────────────────────────────────┐
│ 📊 Telegram Discussions Analyzer         [Stats]   │
├─────────────────────────────────────────────────────┤
│                                                     │
│  Фильтры:                                          │
│  [Priority: ☑️High ☑️Medium ☑️Low]                  │
│  [Complexity: ▬▬▬▬○ 1-5]                           │
│  [Value: ▬▬▬○▬ 1-10]                               │
│  [Chat: All ▼] [Date: 2025-11-05 to 2025-11-07]   │
│  [Сбросить]                                         │
│                                                     │
│  Сортировка: [По дате ▼] [↓ Новые первыми]         │
│                                                     │
├─────────────────────────────────────────────────────┤
│                                                     │
│  ┌─────────────────────────────────────────────┐   │
│  │ 🔴 HIGH  Глобалы vs Синглтоны             │   │
│  │ ⭐⭐⭐ Complexity | 🎯 7/10 Value            │   │
│  │ 👥 7 participants | 💬 25 messages         │   │
│  │ 📅 2025-11-07 | 💬 ru_python              │   │
│  │ [Подробнее →]                              │   │
│  └─────────────────────────────────────────────┘   │
│                                                     │
│  ┌─────────────────────────────────────────────┐   │
│  │ 🟢 LOW  Symlink vs Junction                │   │
│  │ ⭐⭐ Complexity | 🎯 4/10 Value              │   │
│  │ ...                                         │   │
│  └─────────────────────────────────────────────┘   │
│                                                     │
│  [← Prev] Page 1 of 1 [Next →]                     │
└─────────────────────────────────────────────────────┘
```

### Детальный просмотр (Modal)

```
┌─────────────────────────────────────────────────────┐
│ Глобалы vs Синглтоны в Python              [✕]    │
├─────────────────────────────────────────────────────┤
│                                                     │
│ 📊 Метрики:                                         │
│ Priority: 🔴 HIGH | Complexity: ⭐⭐⭐ (3/5)         │
│ Sentiment: 😐 Neutral | Value: 🎯 7/10             │
│ Participants: 7 | Messages: 25                     │
│                                                     │
│ 📝 Summary:                                         │
│ Обсуждение плюсов и минусов использования...       │
│                                                     │
│ 🔍 Keywords: глобалы, синглтон, Python             │
│                                                     │
│ 💡 Expert Comment:                                  │
│ ┌─ Problem Analysis ─────────────────────────┐     │
│ │ Проблема заключается в выборе между...    │     │
│ └─────────────────────────────────────────────┘     │
│ ┌─ Common Mistakes ──────────────────────────┐     │
│ │ • Использование глобальных переменных...   │     │
│ │ • Переоценка преимуществ синглтонов        │     │
│ └─────────────────────────────────────────────┘     │
│ ┌─ Best Practices ───────────────────────────┐     │
│ │ • Использование классов вместо глобальных  │     │
│ │ • Избегание ленивой инициализации...       │     │
│ └─────────────────────────────────────────────┘     │
│ ┌─ Actionable Insights ──────────────────────┐     │
│ │ • Использовать замыкание для простых...    │     │
│ │ • Избегать глобальных переменных...        │     │
│ └─────────────────────────────────────────────┘     │
│ ┌─ Learning Resources ───────────────────────┐     │
│ │ 🔗 https://docs.python.org/3/glossary...   │     │
│ │ 🔗 https://www.python.org/dev/peps...      │     │
│ └─────────────────────────────────────────────┘     │
│                                                     │
│ 👥 Participants:                                    │
│ Владимир, lightmanLP, Tishka17, Kan, ...          │
│                                                     │
│ 💬 Telegram Messages:                               │
│ 🔗 t.me/ru_python/2641549                          │
│ 🔗 t.me/ru_python/2641548                          │
│ ...                                                 │
└─────────────────────────────────────────────────────┘
```

### Цветовая схема (минималистичная)

**Priority Badges:**
- 🔴 HIGH: `#dc3545` (Bootstrap danger)
- 🟡 MEDIUM: `#ffc107` (Bootstrap warning)
- 🟢 LOW: `#28a745` (Bootstrap success)

**General:**
- Primary: `#0d6efd` (Bootstrap primary)
- Background: `#f8f9fa` (light gray)
- Text: `#212529` (dark gray)
- Border: `#dee2e6` (light border)

---

## 🐳 Docker Integration

### Shared Volume
```yaml
volumes:
  analyzer_output:
    driver: local
    driver_opts:
      type: none
      o: bind
      device: ./output  # из tg_analyzer
```

### docker-compose.yml (tg_web)
```yaml
version: '3.8'

services:
  web:
    build: .
    container_name: tg_web
    ports:
      - "8080:8080"
    volumes:
      - analyzer_output:/data:ro  # Read-only
    environment:
      - DATA_PATH=/data
    restart: unless-stopped

volumes:
  analyzer_output:
    external: true
    name: tg_analyzer_output
```

### Dockerfile
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ ./backend/
COPY frontend/ ./frontend/

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8080"]
```

---

## 📦 Зависимости

### requirements.txt
```
fastapi==0.104.1
uvicorn[standard]==0.24.0
pydantic==2.5.0
python-multipart==0.0.6
```

---

## 🧪 План тестирования

### Ручное тестирование
1. ✅ Загрузка главной страницы
2. ✅ Отображение списка дискуссий
3. ✅ Фильтрация по priority
4. ✅ Фильтрация по complexity
5. ✅ Фильтрация по practical_value
6. ✅ Сортировка (все варианты)
7. ✅ Детальный просмотр (modal)
8. ✅ Отображение 5 разделов expert_comment
9. ✅ Кликабельные ссылки на Telegram
10. ✅ Pagination

### Автоматическое (опционально Phase 2)
- pytest для backend endpoints
- Selenium для frontend UI

---

## 📝 План реализации

### Этап 1: Backend (FastAPI)
1. Создать структуру проекта
2. Настроить FastAPI app
3. Реализовать `discussion_loader.py` (чтение JSON)
4. Реализовать API endpoints
5. Добавить CORS middleware
6. Протестировать через curl/Postman

### Этап 2: Frontend (HTML/CSS/JS)
1. Создать `index.html` с Bootstrap
2. Реализовать `api.js` (Fetch API calls)
3. Реализовать `ui.js` (рендеринг карточек)
4. Добавить фильтры и сортировку
5. Реализовать modal для детального просмотра
6. Стилизовать через `style.css`

### Этап 3: Docker Integration
1. Создать Dockerfile
2. Создать docker-compose.yml
3. Настроить shared volume
4. Протестировать запуск

### Этап 4: Документация
1. Создать README.md
2. Добавить примеры использования
3. Описать API endpoints
4. Инструкции по запуску

---

## ✅ Критерии завершения

- [ ] Backend API работает и возвращает корректные данные
- [ ] Frontend отображает список дискуссий
- [ ] Фильтры и сортировка работают корректно
- [ ] Детальный просмотр показывает все 5 разделов expert_comment
- [ ] Docker контейнер запускается и читает данные из shared volume
- [ ] README содержит инструкции по запуску
- [ ] Приложение протестировано на реальных данных (4 дискуссии)

---

## 🚀 Следующие этапы (Phase 2)

- Статистика с графиками (Chart.js)
- Поиск по keywords
- Export в JSON/CSV
- Темная тема
- Аутентификация (опционально)
- CI/CD для автоматического деплоя

---

**Статус**: Ready to implement!  
**Estimated time**: 4-6 hours для MVP
