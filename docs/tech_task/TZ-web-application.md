# TZ: Веб-приложение для публикации и подписки на дискуссии из Telegram

## Статус
- [ ] В работе
- [ ] Реализовано
- [ ] Протестировано

## Дата создания
2025-11-07

---

## Бизнес-цель

Превратить технический инструмент анализа Telegram чатов в **коммерческий продукт** для широкой аудитории.

### Проблема
Сейчас есть:
- ✅ `python-tg`: Fetcher для сбора сообщений (работает)
- ✅ `tg_analyzer`: Analyzer для извлечения дискуссий (работает)
- ❌ **Нет способа для пользователей просматривать результаты**
- ❌ **Нет монетизации**
- ❌ **Порог входа слишком высокий** (нужен Python, CLI, JSON)

### Решение
Создать **полноценное веб-приложение** для:
1. **Публикации**: Красивое отображение дискуссий с фильтрами
2. **Поиска**: Full-text search по темам, keywords, контенту
3. **Подписки**: Email/RSS уведомления о новых дискуссиях
4. **Монетизации**: Платные подписки для доступа к истории и фильтрам

---

## Целевая аудитория

### Primary (приоритет)
- **Python разработчики** из ru_python, pythonstepikchat
- **Активные участники чатов**, которые хотят не пропустить важные обсуждения
- **Новички**, которые хотят учиться на примерах из чата

### Secondary
- **Community менеджеры** других Telegram чатов (React, DevOps, ML)
- **Рекрутеры**, ищущие активных разработчиков
- **Контент-криэйторы**, ищущие темы для статей/видео

### Размер рынка
- ru_python: 30,000+ участников → **300-500 потенциальных платных подписчиков** (1-2%)
- 10+ крупных Python чатов → **3,000-5,000 общая база**

---

## Ценностное предложение

### Для пользователей
**"GitHub Trending, но для Telegram чатов"**

- ✅ **Экономия времени**: Не читать 500+ сообщений, только 15 дискуссий
- ✅ **Приоритизация**: Видеть важные темы (high priority) первыми
- ✅ **Обучение**: Экспертные комментарии с best practices и ссылками
- ✅ **История**: Поиск по старым обсуждениям (что было месяц назад?)
- ✅ **Персонализация**: Подписка только на интересные темы (#async, #django)

### Уникальность (vs конкуренты)
| Сервис | Поиск | Анализ | Приоритизация | Экспертные комментарии |
|--------|-------|---------|---------------|------------------------|
| Telegram Search | ✅ | ❌ | ❌ | ❌ |
| ChatGPT summary | ❌ | ✅ | ❌ | ⚠️ (требует промпт) |
| Linen.dev | ✅ | ✅ | ❌ | ❌ |
| **Наш продукт** | ✅ | ✅ | ✅ | ✅ |

---

## Функциональные требования

### MVP (Минимальный продукт) - 20-30 часов

#### 1. Публикация дискуссий (10 часов)

**Backend (FastAPI):**
```python
# API Endpoints
GET  /api/chats                          # Список чатов
GET  /api/chats/{chat_name}/discussions  # Дискуссии чата
GET  /api/discussions/{id}               # Детали дискуссии
GET  /api/search?q={query}               # Поиск по всем дискуссиям

# Query параметры для /discussions:
?date=2025-11-05              # Конкретная дата
?date_from=2025-11-01         # Диапазон дат
?date_to=2025-11-05
?priority=high                # Фильтр по приоритету
?complexity=3                 # Фильтр по сложности
?keywords=async,django        # Фильтр по ключевым словам
?limit=20&offset=0            # Пагинация
```

**Database (PostgreSQL):**
```sql
-- Таблицы
chats (
  id, name, title, description, 
  telegram_url, subscriber_count, 
  created_at, updated_at
)

discussions (
  id, chat_id, date, topic, 
  keywords[], participants[], 
  summary, expert_comment (JSONB),
  message_links[], 
  priority, complexity, sentiment, practical_value,
  participant_count, message_count,
  created_at, updated_at
)

users (
  id, email, username, password_hash,
  subscription_tier, subscription_expires_at,
  created_at, last_login_at
)

subscriptions (
  id, user_id, chat_id,
  filters (JSONB),  # {priority: "high", keywords: ["async"]}
  notification_type,  # email, rss
  frequency,  # daily, weekly, instant
  created_at, updated_at
)
```

**Frontend (React + TailwindCSS):**
```
Components:
- DiscussionList: Список дискуссий с фильтрами
- DiscussionCard: Карточка дискуссии (topic, summary, tags)
- DiscussionDetail: Полная дискуссия с message_links
- FilterPanel: Фильтры (priority, complexity, keywords)
- SearchBar: Поиск с автодополнением
```

**Features:**
- [ ] Список всех дискуссий с фильтрами
- [ ] Детальный просмотр дискуссии
- [ ] Ссылки на оригинальные сообщения в Telegram
- [ ] Теги priority/complexity с цветовой кодировкой
- [ ] Responsive design (мобильная версия)

---

#### 2. Поиск (5 часов)

**Full-text search (PostgreSQL):**
```sql
-- Создать GIN индекс для быстрого поиска
CREATE INDEX discussions_search_idx ON discussions 
USING GIN(to_tsvector('russian', topic || ' ' || summary));

-- Поиск
SELECT * FROM discussions
WHERE to_tsvector('russian', topic || ' ' || summary) @@ 
      plainto_tsquery('russian', 'async await');
```

**Features:**
- [ ] Поиск по topic, keywords, summary, expert_comment
- [ ] Фильтрация результатов по priority, complexity, date
- [ ] Сортировка по relevance, date, practical_value
- [ ] Подсветка найденных слов
- [ ] Автодополнение на основе популярных keywords

---

#### 3. Подписки (5 часов)

**Email notifications (SendGrid/Mailgun):**
```python
# Скрипт для отправки дневного дайджеста
async def send_daily_digest():
    users = await get_users_with_subscription(frequency="daily")
    for user in users:
        discussions = await get_new_discussions(
            chat_id=user.subscriptions.chat_id,
            filters=user.subscriptions.filters,
            since=datetime.now() - timedelta(days=1)
        )
        if discussions:
            await send_email(
                to=user.email,
                subject=f"Новые дискуссии в {chat.title}",
                template="daily_digest",
                context={"discussions": discussions}
            )
```

**RSS feed:**
```xml
<!-- /api/chats/{chat_name}/rss -->
<rss version="2.0">
  <channel>
    <title>Python (@ru_python) - Дискуссии</title>
    <item>
      <title>[High] ИИ и его влияние на программистов</title>
      <description>Обсуждение влияния ИИ на профессию...</description>
      <link>https://tg-discussions.com/discussions/123</link>
      <pubDate>Tue, 05 Nov 2025 12:00:00 GMT</pubDate>
      <category>async</category>
      <category>best-practices</category>
    </item>
  </channel>
</rss>
```

**Features:**
- [ ] Email подписка на новые дискуссии (daily/weekly digest)
- [ ] Настройка фильтров подписки (priority, keywords, complexity)
- [ ] RSS feed для каждого чата
- [ ] Персональный RSS с пользовательскими фильтрами
- [ ] Unsubscribe link в каждом email

---

#### 4. Монетизация (5-10 часов)

**Subscription Tiers:**
```python
class SubscriptionTier(Enum):
    FREE = "free"
    PRO = "pro"
    BUSINESS = "business"

TIER_LIMITS = {
    "free": {
        "price": 0,
        "history_days": 7,
        "priority_filter": ["high"],  # только high priority
        "chats": 1,
        "api_access": False,
        "email_digest": False,
    },
    "pro": {
        "price": 500,  # руб/мес
        "history_days": 365,
        "priority_filter": ["high", "medium", "low"],
        "chats": 5,
        "api_access": False,
        "email_digest": True,
    },
    "business": {
        "price": 2000,  # руб/мес
        "history_days": 999999,  # unlimited
        "priority_filter": ["high", "medium", "low"],
        "chats": 999,  # unlimited
        "api_access": True,
        "email_digest": True,
        "webhooks": True,
    },
}
```

**Payment Integration (YooKassa):**
```python
# Создание платежа
payment = Payment.create({
    "amount": {"value": "500.00", "currency": "RUB"},
    "confirmation": {
        "type": "redirect",
        "return_url": "https://tg-discussions.com/payment/success"
    },
    "description": f"Подписка Pro на 1 месяц"
})

# Webhook для подтверждения оплаты
@app.post("/api/webhooks/yookassa")
async def yookassa_webhook(payment_data: dict):
    if payment_data["status"] == "succeeded":
        user = await get_user_by_payment_id(payment_data["id"])
        await upgrade_subscription(user, tier="pro", months=1)
```

**Features:**
- [ ] User authentication (JWT)
- [ ] Registration/Login pages
- [ ] Subscription management dashboard
- [ ] Payment integration (YooKassa/Stripe)
- [ ] Automatic subscription renewal
- [ ] Billing history
- [ ] Tier-based access control

---

### Post-MVP Features (Future)

#### 5. Analytics Dashboard (5-7 часов)
- [ ] Графики трендов (популярность тем за месяц)
- [ ] Top keywords облако тегов
- [ ] Sentiment analysis over time
- [ ] Most active participants leaderboard

#### 6. Social Features (5-7 часов)
- [ ] Комментарии к дискуссиям
- [ ] Лайки/сохранение в закладки
- [ ] Шаринг ссылок на дискуссии (Open Graph meta tags)
- [ ] User profiles с избранными темами

#### 7. Advanced Search (3-5 часов)
- [ ] Semantic search (vector embeddings)
- [ ] Поиск похожих дискуссий
- [ ] Фильтр по датам (range picker)
- [ ] Saved searches

#### 8. API для разработчиков (3-5 часов)
- [ ] REST API с аутентификацией (API keys)
- [ ] Rate limiting
- [ ] API documentation (Swagger/OpenAPI)
- [ ] Webhooks для новых дискуссий

---

## Технические решения

### Архитектура

```
┌─────────────────┐      ┌──────────────────┐      ┌─────────────────┐
│  python-tg      │      │  tg_analyzer     │      │   tg_web        │
│  (Fetcher)      │─────▶│  (Analyzer)      │─────▶│  (Web App)      │
│  Docker         │      │  Docker          │      │  Docker         │
└─────────────────┘      └──────────────────┘      └─────────────────┘
       │                        │                          │
       ▼                        ▼                          ▼
   PostgreSQL              Output JSON               PostgreSQL
   (messages)            (discussions)           (discussions, users)
                                                         │
                                                         ▼
                                                   Frontend (React)
                                                         │
                                                         ▼
                                                     Users
```

### Tech Stack

**Backend:**
- **Framework**: FastAPI (async, fast, modern)
- **Database**: PostgreSQL 15 (full-text search, JSONB)
- **ORM**: SQLAlchemy 2.0 (async)
- **Auth**: JWT tokens (python-jose)
- **Email**: SendGrid (transactional emails)
- **Payments**: YooKassa (российские платежи)
- **Cache**: Redis (session storage, rate limiting)

**Frontend:**
- **Framework**: React 18 (latest)
- **UI Library**: TailwindCSS + shadcn/ui
- **State Management**: Zustand (lightweight)
- **HTTP Client**: TanStack Query (caching, retry)
- **Routing**: React Router v6
- **Build Tool**: Vite (fast HMR)

**Infrastructure:**
- **Containerization**: Docker + Docker Compose
- **Reverse Proxy**: Nginx (SSL, static files)
- **Observability**: Existing observability-stack (Loki, Prometheus, Grafana)
- **CI/CD**: GitHub Actions
- **Hosting**: VPS (Hetzner/DigitalOcean) или Railway.app

**Development:**
- **Linting**: ESLint (frontend), black/isort (backend)
- **Type Checking**: TypeScript (frontend), mypy (backend)
- **Testing**: pytest (backend), Vitest (frontend)
- **API Docs**: OpenAPI/Swagger (auto-generated by FastAPI)

---

## Структура проекта

```
tg_web/
├── backend/
│   ├── src/
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── chats.py          # Endpoints для чатов
│   │   │   ├── discussions.py    # Endpoints для дискуссий
│   │   │   ├── auth.py           # Аутентификация
│   │   │   ├── subscriptions.py  # Подписки
│   │   │   ├── payments.py       # Платежи
│   │   │   └── search.py         # Поиск
│   │   ├── core/
│   │   │   ├── config.py         # Settings (env vars)
│   │   │   ├── security.py       # JWT, password hashing
│   │   │   └── database.py       # DB connection
│   │   ├── models/
│   │   │   ├── chat.py
│   │   │   ├── discussion.py
│   │   │   ├── user.py
│   │   │   └── subscription.py
│   │   ├── services/
│   │   │   ├── discussion_service.py  # Business logic
│   │   │   ├── search_service.py
│   │   │   ├── email_service.py
│   │   │   └── payment_service.py
│   │   ├── repositories/
│   │   │   ├── discussion_repository.py
│   │   │   ├── user_repository.py
│   │   │   └── subscription_repository.py
│   │   └── main.py               # FastAPI app entry
│   ├── alembic/                  # Database migrations
│   ├── tests/
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── DiscussionList.tsx
│   │   │   ├── DiscussionCard.tsx
│   │   │   ├── DiscussionDetail.tsx
│   │   │   ├── FilterPanel.tsx
│   │   │   ├── SearchBar.tsx
│   │   │   └── Navbar.tsx
│   │   ├── pages/
│   │   │   ├── HomePage.tsx
│   │   │   ├── ChatPage.tsx
│   │   │   ├── DiscussionPage.tsx
│   │   │   ├── SearchPage.tsx
│   │   │   ├── LoginPage.tsx
│   │   │   ├── RegisterPage.tsx
│   │   │   ├── DashboardPage.tsx
│   │   │   └── PricingPage.tsx
│   │   ├── hooks/
│   │   │   ├── useDiscussions.ts
│   │   │   ├── useSearch.ts
│   │   │   └── useAuth.ts
│   │   ├── api/
│   │   │   └── client.ts         # API client
│   │   ├── stores/
│   │   │   └── authStore.ts      # Zustand store
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── public/
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   └── Dockerfile
├── docker-compose.yml             # All services
├── nginx/
│   └── nginx.conf                 # Reverse proxy config
├── .env.example
├── .gitignore
├── README.md
└── docs/
    └── tech_task/
        └── TZ-web-application.md
```

---

## План реализации

### Phase 1: Backend MVP (12-15 часов)

#### Week 1: Core Backend
- [ ] Настройка проекта (FastAPI, PostgreSQL, Docker)
- [ ] Database models (SQLAlchemy)
- [ ] Alembic migrations
- [ ] Repositories для discussions, chats
- [ ] API endpoints:
  - `GET /api/chats`
  - `GET /api/chats/{name}/discussions`
  - `GET /api/discussions/{id}`
- [ ] Загрузка данных из JSON (миграция из tg_analyzer output/)
- [ ] Unit tests для repositories

#### Week 2: Search & Auth
- [ ] Full-text search implementation
- [ ] `GET /api/search` endpoint
- [ ] JWT authentication
- [ ] User registration/login endpoints
- [ ] Password hashing (bcrypt)
- [ ] Integration tests

---

### Phase 2: Frontend MVP (10-12 часов)

#### Week 3: Core UI
- [ ] Настройка React + Vite + TailwindCSS
- [ ] Routing (React Router)
- [ ] API client setup (TanStack Query)
- [ ] Components:
  - DiscussionList
  - DiscussionCard
  - DiscussionDetail
  - FilterPanel
- [ ] Pages:
  - HomePage (список чатов)
  - ChatPage (дискуссии чата)
  - DiscussionPage (детали)

#### Week 4: Search & Auth UI
- [ ] SearchBar component with autocomplete
- [ ] SearchPage with filters
- [ ] LoginPage / RegisterPage
- [ ] Auth context / Zustand store
- [ ] Protected routes
- [ ] Responsive design (mobile-first)

---

### Phase 3: Subscriptions & Payments (8-10 часов)

#### Week 5: Subscriptions Backend
- [ ] Subscription models
- [ ] Email service (SendGrid integration)
- [ ] Daily digest script (cron job)
- [ ] RSS feed generation
- [ ] Subscription CRUD endpoints

#### Week 6: Payments
- [ ] YooKassa integration
- [ ] Payment models
- [ ] Webhook handling
- [ ] Subscription upgrade/downgrade logic
- [ ] Billing dashboard API

#### Week 7: Frontend Monetization
- [ ] PricingPage (subscription tiers)
- [ ] DashboardPage (user subscriptions)
- [ ] Payment flow UI
- [ ] Subscription management UI

---

### Phase 4: Polish & Deploy (5-7 часов)

#### Week 8: Testing & Optimization
- [ ] End-to-end tests (Playwright)
- [ ] Performance optimization (caching, indexing)
- [ ] SEO optimization (meta tags, sitemap)
- [ ] Error handling improvements
- [ ] Loading states, skeletons

#### Week 9: Deployment
- [ ] Docker Compose production setup
- [ ] Nginx configuration
- [ ] SSL certificates (Let's Encrypt)
- [ ] Environment variables setup
- [ ] CI/CD pipeline (GitHub Actions)
- [ ] Deploy to VPS
- [ ] Monitoring setup (observability-stack integration)

---

## Метрики успеха

### Product Metrics (3 месяца после запуска)

| Метрика | Target | Measurement |
|---------|--------|-------------|
| **MAU** (Monthly Active Users) | 500+ | Google Analytics |
| **Paid Subscribers** | 50+ | Database count |
| **Conversion Rate** | 10% | Free → Pro |
| **Churn Rate** | <20% | Monthly subscription cancellations |
| **MRR** (Monthly Recurring Revenue) | 25,000₽ | 50 × 500₽ |
| **Search Queries/day** | 100+ | Application logs |
| **Email Open Rate** | >30% | SendGrid analytics |

### Technical Metrics

| Метрика | Target | Measurement |
|---------|--------|-------------|
| **API Response Time** | <200ms (p95) | Prometheus |
| **Page Load Time** | <2s | Lighthouse |
| **Uptime** | >99.5% | Uptime monitor |
| **Test Coverage** | >80% | pytest-cov, Vitest |
| **Error Rate** | <1% | Sentry |

---

## Бизнес-модель

### Revenue Streams

#### 1. Subscription Plans
```
Free:      0₽/мес    × 450 users  = 0₽
Pro:     500₽/мес    × 40 users   = 20,000₽
Business: 2000₽/мес  × 10 users   = 20,000₽
─────────────────────────────────────────────
Total MRR:                        = 40,000₽
Total ARR:                        = 480,000₽
```

#### 2. Custom Solutions (Future)
- White-label для корпоративных чатов: **50,000₽/setup + 10,000₽/мес**
- API access для партнеров: **5,000₽/мес**

#### 3. Affiliate (Future)
- Курсы Python (affiliate links в expert_comment): **~5,000₽/мес**

---

### Cost Structure (Monthly)

| Статья | Стоимость |
|--------|-----------|
| **VPS Hosting** (4 vCPU, 8GB RAM) | 1,500₽ |
| **Domain + SSL** | 200₽ |
| **SendGrid** (10K emails) | 400₽ |
| **GigaChat Pro** (анализ 10 чатов) | 3,000₽ |
| **YooKassa commission** (2% от MRR) | 800₽ |
| **Backup storage** | 300₽ |
| **Total Operating Costs** | **6,200₽** |

**Profit Margin**: 40,000₽ - 6,200₽ = **33,800₽/мес** (84% margin)

---

### Break-Even Analysis

**Точка безубыточности:**
- Operating costs: 6,200₽/мес
- Pro subscription: 500₽/мес
- **Минимум платных подписчиков**: 13 users

**Break-even timeline:**
- Week 1-2: 0 paying users (в разработке)
- Week 3-4: 5 users (early adopters, бета-тестеры)
- Week 5-8: 13+ users (break-even, запуск маркетинга)
- Month 3: 40+ users (profitable)

---

## Риски и митигация

| Риск | Вероятность | Влияние | Митигация |
|------|-------------|---------|-----------|
| **Низкий спрос** (мало платных подписчиков) | Средняя | Высокий | - Бесплатная beta для первых 100 users<br>- Сбор feedback до разработки<br>- Freemium модель для роста базы |
| **Технические проблемы** (баги, даунтайм) | Средняя | Средний | - Comprehensive testing (>80% coverage)<br>- Monitoring (observability-stack)<br>- Staging environment для тестирования |
| **Конкуренты** (кто-то запустит аналог) | Низкая | Средний | - First mover advantage<br>- Фокус на качестве (GigaChat анализ)<br>- Постоянное улучшение (roadmap) |
| **Превышение GigaChat лимитов** | Средняя | Средний | - Кэширование результатов<br>- Инкрементальная обработка<br>- Мониторинг использования токенов |
| **Блокировка Telegram** (ограничение API) | Низкая | Высокий | - Соблюдение Telegram ToS<br>- Rate limiting<br>- Backup план (manual dump) |
| **Churn rate высокий** (пользователи уходят) | Средняя | Высокий | - Улучшение продукта по feedback<br>- Email retention campaigns<br>- Loyalty программа (скидки за год) |

---

## Go-to-Market Strategy

### Launch Plan

#### Phase 1: Beta (Week 1-4)
- [ ] Закрытая beta для 50 активных участников ru_python
- [ ] Бесплатный доступ на 3 месяца
- [ ] Сбор feedback через форму + интервью
- [ ] Итерации по UX на основе feedback

#### Phase 2: Public Launch (Week 5-8)
- [ ] Пост в ru_python о запуске
- [ ] Freemium модель (доступ к последним 7 дням бесплатно)
- [ ] Landing page с примерами дискуссий
- [ ] Demo video (2-3 минуты)
- [ ] Press release в Python-сообщества

#### Phase 3: Growth (Month 3-6)
- [ ] Content marketing (статьи на Habr, dev.to)
- [ ] SEO optimization для поиска по темам
- [ ] Партнерства с другими чатами (React, DevOps)
- [ ] Referral program (месяц бесплатно за друга)

---

### Marketing Channels

#### Organic (Free)

1. **Telegram**:
   - Анонс в ru_python (30K participants)
   - Посты в pythonstepikchat (15K)
   - Создание собственного канала с highlights

2. **Social Media**:
   - Twitter/X: Daily highlights интересных дискуссий
   - LinkedIn: Посты для профессионалов
   - Habr: Статья "Как я проанализировал 10,000 сообщений из Python чата"

3. **SEO**:
   - Оптимизация под запросы "python обсуждения", "лучшие темы python чата"
   - Sitemap для индексации дискуссий
   - Meta tags для шаринга в соцсетях

#### Paid (Budget: 10,000₽/мес)

1. **Telegram Ads**:
   - Таргетинг на Python чаты
   - 5,000₽/мес

2. **Google Ads**:
   - Поиск по "python чат", "learn python russian"
   - 3,000₽/мес

3. **Influencer Marketing**:
   - Спонсорство Python-блогеров (YouTube)
   - 2,000₽/мес

**Expected CAC** (Cost per Acquisition): ~200₽
**LTV** (Lifetime Value): 500₽ × 12 месяцев = 6,000₽
**LTV/CAC Ratio**: 30x (отлично!)

---

## Дальнейшее развитие

### Roadmap (6-12 месяцев)

#### Q1 2026: Analytics & Insights
- [ ] Trend analysis (какие темы растут)
- [ ] Predictive analytics (что будет популярно)
- [ ] Comparison между чатами (ru_python vs pythonstepikchat)
- [ ] Sentiment tracking over time

#### Q2 2026: Community Features
- [ ] User comments на дискуссии
- [ ] Upvoting дискуссий (Reddit-style)
- [ ] Expert badges (verified contributors)
- [ ] Job board (компании ищут активных участников)

#### Q3 2026: Multi-Language Expansion
- [ ] English Python chats (Python Discord, r/learnpython)
- [ ] Automatic translation (Russian ↔ English)
- [ ] Multi-language search

#### Q4 2026: Platform Expansion
- [ ] Discord support
- [ ] Slack support
- [ ] API marketplace (third-party integrations)

---

## Критерии завершения MVP

### Backend
- [ ] All core API endpoints working
- [ ] PostgreSQL database deployed
- [ ] Full-text search functional
- [ ] JWT authentication implemented
- [ ] Unit tests >80% coverage
- [ ] API documentation (Swagger)

### Frontend
- [ ] All core pages implemented
- [ ] Responsive design (mobile + desktop)
- [ ] Search with filters working
- [ ] Auth flow complete (register, login, logout)
- [ ] Error handling & loading states

### Integration
- [ ] Docker Compose setup working
- [ ] Data migration from tg_analyzer successful
- [ ] Email sending functional
- [ ] Payment flow tested (sandbox)
- [ ] Observability integrated (Loki, Prometheus)

### Deployment
- [ ] Deployed to production VPS
- [ ] SSL configured
- [ ] Backups automated
- [ ] CI/CD pipeline working
- [ ] Monitoring dashboards created

---

## Приложения

### A. Database Schema (ERD)

```sql
-- Full schema с индексами и constraints
CREATE TABLE chats (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    telegram_url VARCHAR(255),
    subscriber_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE discussions (
    id SERIAL PRIMARY KEY,
    chat_id INTEGER REFERENCES chats(id) ON DELETE CASCADE,
    date DATE NOT NULL,
    topic VARCHAR(500) NOT NULL,
    keywords TEXT[] DEFAULT '{}',
    participants TEXT[] DEFAULT '{}',
    summary TEXT NOT NULL,
    expert_comment JSONB,
    message_links TEXT[] DEFAULT '{}',
    
    -- New fields from TZ-improvements
    priority VARCHAR(10) CHECK (priority IN ('high', 'medium', 'low')),
    complexity INTEGER CHECK (complexity BETWEEN 1 AND 5),
    sentiment VARCHAR(10) CHECK (sentiment IN ('positive', 'negative', 'neutral', 'mixed')),
    practical_value INTEGER CHECK (practical_value BETWEEN 1 AND 10),
    participant_count INTEGER,
    message_count INTEGER,
    
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    
    -- Индексы для поиска и фильтрации
    CONSTRAINT unique_discussion UNIQUE(chat_id, date, topic)
);

CREATE INDEX idx_discussions_chat_date ON discussions(chat_id, date DESC);
CREATE INDEX idx_discussions_priority ON discussions(priority);
CREATE INDEX idx_discussions_keywords ON discussions USING GIN(keywords);
CREATE INDEX idx_discussions_search ON discussions USING GIN(
    to_tsvector('russian', topic || ' ' || summary)
);

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    subscription_tier VARCHAR(20) DEFAULT 'free' 
        CHECK (subscription_tier IN ('free', 'pro', 'business')),
    subscription_expires_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW(),
    last_login_at TIMESTAMP
);

CREATE TABLE subscriptions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    chat_id INTEGER REFERENCES chats(id) ON DELETE CASCADE,
    filters JSONB DEFAULT '{}',
    notification_type VARCHAR(20) DEFAULT 'email' 
        CHECK (notification_type IN ('email', 'rss')),
    frequency VARCHAR(20) DEFAULT 'daily'
        CHECK (frequency IN ('instant', 'daily', 'weekly')),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    
    CONSTRAINT unique_user_chat_subscription UNIQUE(user_id, chat_id)
);

CREATE TABLE payments (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    amount DECIMAL(10, 2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'RUB',
    status VARCHAR(20) DEFAULT 'pending'
        CHECK (status IN ('pending', 'succeeded', 'failed', 'cancelled')),
    payment_method VARCHAR(50),
    external_payment_id VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

---

### B. API Endpoints Specification

```yaml
# OpenAPI 3.0 spec (краткая версия)

/api/chats:
  get:
    summary: Get list of all chats
    responses:
      200:
        schema:
          type: array
          items:
            type: object
            properties:
              id: integer
              name: string
              title: string
              subscriber_count: integer

/api/chats/{chat_name}/discussions:
  get:
    summary: Get discussions for specific chat
    parameters:
      - name: chat_name
        in: path
        required: true
      - name: date
        in: query
        schema: {type: string, format: date}
      - name: priority
        in: query
        schema: {enum: [high, medium, low]}
      - name: limit
        in: query
        schema: {type: integer, default: 20}
      - name: offset
        in: query
        schema: {type: integer, default: 0}
    responses:
      200:
        schema:
          type: object
          properties:
            discussions: array
            total: integer
            limit: integer
            offset: integer

/api/discussions/{id}:
  get:
    summary: Get discussion details
    parameters:
      - name: id
        in: path
        required: true
    responses:
      200:
        schema:
          $ref: '#/components/schemas/Discussion'

/api/search:
  get:
    summary: Search discussions
    parameters:
      - name: q
        in: query
        required: true
        schema: {type: string}
      - name: priority
        in: query
      - name: complexity
        in: query
      - name: date_from
        in: query
      - name: date_to
        in: query
    responses:
      200:
        schema:
          type: object
          properties:
            results: array
            total: integer

/api/auth/register:
  post:
    summary: Register new user
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            properties:
              email: string
              username: string
              password: string
    responses:
      201:
        schema:
          type: object
          properties:
            user: object
            access_token: string

/api/auth/login:
  post:
    summary: Login user
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            properties:
              email: string
              password: string
    responses:
      200:
        schema:
          type: object
          properties:
            access_token: string
            token_type: string

/api/subscriptions:
  get:
    summary: Get user's subscriptions
    security:
      - BearerAuth: []
    responses:
      200:
        schema:
          type: array
  
  post:
    summary: Create new subscription
    security:
      - BearerAuth: []
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            properties:
              chat_id: integer
              filters: object
              frequency: string
    responses:
      201:
        schema:
          $ref: '#/components/schemas/Subscription'
```

---

## Заключение

Веб-приложение для публикации и подписки на дискуссии из Telegram — это **критически важный компонент** для превращения технической утилиты в коммерческий продукт.

### Ключевые преимущества:
1. ✅ **Монетизация**: 40,000₽/мес MRR потенциал
2. ✅ **User Experience**: Снижение порога входа с CLI → Web UI
3. ✅ **Scalability**: От 100 программистов → 10,000+ пользователей
4. ✅ **Unique Value**: "GitHub Trending для Telegram чатов"
5. ✅ **Feasibility**: 20-30 часов на MVP, проверенный стек

### Рекомендация:
**Start with MVP (20-30 hours) → Validate demand → Iterate based on feedback**

**Next Steps:**
1. Создать базовую структуру проекта
2. Настроить Docker Compose для разработки
3. Имплементировать Backend Phase 1 (core API)
4. Имплементировать Frontend Phase 1 (core UI)
5. Deploy MVP и собрать первых beta-users
