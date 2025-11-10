# TZ: Authentication & Authorization System

**Дата создания:** 2025-11-08  
**Статус:** In Progress  
**Автор:** AI Agent  
**Версия:** 1.0

---

## 1. Business Goal

Создать систему аутентификации и авторизации для монетизации Web Dashboard, обеспечивающую:
- Безопасный вход через Google OAuth2
- Управление подписками с разными тарифными планами
- Rate limiting по уровню доступа
- Admin панель для управления сервисами инфраструктуры

**Целевая аудитория:**
- Free users: тестирование функционала (20 запросов/день)
- Pro users: регулярное использование для аналитики ($12/мес)
- Enterprise users: интеграция через API, кастомизация ($49/мес)
- Administrators: управление инфраструктурой

---

## 2. Functional Requirements

### 2.1 Аутентификация

#### OAuth2 через Google
- **Провайдер:** Google Identity Platform
- **Метод:** Authorization Code Flow
- **Scope:** `openid email profile`
- **Получаемые данные:**
  - `google_id` (sub)
  - `email`
  - `name`
  - `picture` (avatar URL)

#### JWT Tokens
- **Access Token:**
  - Срок жизни: 15 минут
  - Payload: `user_id`, `email`, `subscription_plan`, `role`
  - Algorithm: HS256
- **Refresh Token:**
  - Срок жизни: 30 дней
  - Хранение: MongoDB collection `refresh_tokens`
  - Автоматическое обновление access token

#### Endpoints
```
POST   /api/auth/google          - Обмен Google auth code на JWT
POST   /api/auth/refresh         - Обновление access token
POST   /api/auth/logout          - Инвалидация refresh token
GET    /api/auth/me              - Получение текущего пользователя
```

### 2.2 Авторизация и Rate Limiting

#### Тарифные планы

**Free Plan (по умолчанию):**
- Лимит: 20 запросов к `/api/discussions` в день
- Доступ: только чтение дискуссий
- Функции:
  - ✅ Просмотр списка дискуссий
  - ✅ Фильтрация и сортировка
  - ✅ Просмотр деталей
  - ❌ Экспорт данных
  - ❌ Закладки
  - ❌ API доступ

**Pro Plan ($12/месяц):**
- Лимит: Unlimited запросов
- Функции:
  - ✅ Все из Free
  - ✅ Экспорт в JSON/CSV
  - ✅ Закладки (избранные дискуссии)
  - ✅ История просмотров
  - ✅ Email уведомления о новых дискуссиях
  - ❌ API доступ

**Enterprise Plan ($49/месяц):**
- Лимит: Unlimited запросов + API
- Функции:
  - ✅ Все из Pro
  - ✅ API ключи (5 ключей)
  - ✅ Программный доступ (REST API)
  - ✅ Приоритетная поддержка
  - ✅ Кастомные фильтры
  - ✅ Webhook уведомления

#### Rate Limiting Mechanism
- **Хранение счетчиков:** MongoDB collection `usage_logs`
- **Проверка:** Middleware на каждый запрос к защищенным endpoints
- **Логика:**
  ```python
  if user.plan == "free":
      daily_count = count_requests_today(user_id)
      if daily_count >= 20:
          return 429 Too Many Requests
  # Pro и Enterprise - без ограничений
  ```
- **Сброс счетчика:** Ежедневно в 00:00 UTC (cron job)

#### Protected Endpoints
```
GET    /api/discussions          - Требует auth, подсчет лимитов
GET    /api/discussions/:id      - Требует auth, подсчет лимитов
POST   /api/export               - Требует Pro+
GET    /api/bookmarks            - Требует Pro+
POST   /api/bookmarks            - Требует Pro+
DELETE /api/bookmarks/:id        - Требует Pro+

# Enterprise only
GET    /api/v1/*                 - Требует API key
POST   /api/v1/webhooks          - Требует API key
```

### 2.3 Платежная интеграция

#### Варианты оплаты (на выбор при реализации)

**Вариант 1: ЮKassa (Рекомендуется для РФ)**
- **Плюсы:** Карты РФ, СБП, электронные кошельки
- **Минусы:** Только для РФ
- **API:** REST API + Webhooks
- **Документация:** https://yookassa.ru/developers

**Вариант 2: Cryptomus**
- **Плюсы:** Криптовалюты (USDT, BTC, ETH), международные платежи
- **Минусы:** Волатильность курса
- **API:** REST API + Callbacks
- **Документация:** https://doc.cryptomus.com/

**Вариант 3: Hybrid (ЮKassa + Cryptomus)**
- Пользователь выбирает способ оплаты при checkout

#### Subscription Flow

1. **Пользователь выбирает план** → Клик на "Upgrade to Pro"
2. **Создание сессии оплаты:**
   ```
   POST /api/payments/create-checkout
   Body: { plan: "pro", payment_method: "yookassa" | "crypto" }
   Response: { checkout_url: "https://...", payment_id: "..." }
   ```
3. **Redirect на страницу оплаты** провайдера
4. **Webhook от провайдера:**
   ```
   POST /api/payments/webhook
   Body: { payment_id, status: "succeeded" | "canceled" }
   Action: Обновить user.subscription_plan в MongoDB
   ```
5. **Redirect обратно** → Success/Cancel page

#### Управление подпиской

- **Customer Portal:** Пользователь может:
  - Отменить подписку (действует до конца оплаченного периода)
  - Изменить тариф (upgrade/downgrade)
  - Просмотреть историю платежей
  - Обновить платежные данные

#### Endpoints
```
POST   /api/payments/create-checkout    - Создать сессию оплаты
POST   /api/payments/webhook             - Webhook от платежного провайдера
GET    /api/payments/portal              - Redirect на управление подпиской
GET    /api/payments/history             - История платежей пользователя
POST   /api/payments/cancel              - Отменить подписку
```

### 2.4 Admin Panel для управления сервисами

#### Цель
Централизованное управление всеми сервисами инфраструктуры:
- `telegram-fetcher` (python-tg)
- `telegram-analyzer` (tg_analyzer)
- `web-dashboard` (tg_web)
- `observability-stack` (Grafana, Prometheus, Loki)

#### Функции Admin панели

**1. Service Management**
- **Список сервисов:**
  ```
  [
    {
      "name": "telegram-fetcher",
      "status": "running" | "stopped" | "error",
      "uptime": "2d 14h 32m",
      "cpu": "12%",
      "memory": "256MB",
      "container_id": "abc123"
    },
    ...
  ]
  ```
- **Действия:**
  - ▶️ Start service
  - ⏸️ Stop service
  - 🔄 Restart service
  - 🗑️ Remove & rebuild
  - 📊 View logs (real-time)
  - 📈 View metrics

**2. Real-time Logs**
- WebSocket connection для стриминга логов
- Фильтрация по уровню (INFO, WARNING, ERROR)
- Поиск по тексту
- Скачивание логов

**3. System Metrics**
- CPU usage per service
- Memory usage per service
- Network I/O
- Disk usage
- Количество запросов к API
- Response time histogram

**4. User Management (бонус)**
- Список всех пользователей
- Фильтр по тарифу
- Блокировка/разблокировка пользователя
- Ручное изменение тарифа (для тестирования)
- Просмотр usage statistics по пользователю

**5. Configuration Management**
- Просмотр и редактирование .env переменных
- Управление конфигами сервисов
- Применение изменений без пересборки

#### Security
- **Роль:** `admin` (отдельное поле в MongoDB users)
- **Проверка:** Middleware требует `role=admin`
- **Первый admin:** Создается вручную через MongoDB или скрипт
- **Admin endpoints:**
  ```
  GET    /api/admin/services              - Список сервисов
  POST   /api/admin/services/:name/start  - Старт
  POST   /api/admin/services/:name/stop   - Стоп
  POST   /api/admin/services/:name/restart - Рестарт
  GET    /api/admin/services/:name/logs   - Логи (WebSocket)
  GET    /api/admin/services/:name/metrics - Метрики
  
  GET    /api/admin/users                 - Список пользователей
  PATCH  /api/admin/users/:id             - Изменить пользователя
  POST   /api/admin/users/:id/block       - Заблокировать
  
  GET    /api/admin/stats                 - Общая статистика
  ```

#### Docker Integration
- **Библиотека:** `docker` Python SDK
- **Управление:** Через Docker socket (`/var/run/docker.sock`)
- **Примонтировать в контейнер:**
  ```yaml
  volumes:
    - /var/run/docker.sock:/var/run/docker.sock:ro
  ```

---

## 3. Technical Decisions

### 3.1 Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         Frontend (React)                     │
│  - Login page (Google OAuth button)                         │
│  - Dashboard (protected routes)                             │
│  - Profile page (subscription info, upgrade)                │
│  - Admin panel (service management, user management)        │
└─────────────────────────────────────────────────────────────┘
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      FastAPI Backend                        │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ Auth Middleware: JWT validation, rate limiting      │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  Routers:                                                   │
│  - /api/auth/*      → OAuth2, JWT tokens                  │
│  - /api/discussions → Protected, rate limited              │
│  - /api/payments/*  → ЮKassa/Cryptomus integration        │
│  - /api/admin/*     → Admin only (Docker SDK)             │
└─────────────────────────────────────────────────────────────┘
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    MongoDB (Infrastructure)                  │
│  Collections:                                               │
│  - users: { google_id, email, subscription, role, ... }    │
│  - subscriptions: { user_id, plan, status, expires_at }    │
│  - usage_logs: { user_id, endpoint, timestamp }            │
│  - refresh_tokens: { user_id, token, expires_at }          │
│  - api_keys: { user_id, key_hash, name, created_at }       │
│  - bookmarks: { user_id, discussion_id }                   │
└─────────────────────────────────────────────────────────────┘
                              ▼
┌─────────────────────────────────────────────────────────────┐
│              Payment Provider (ЮKassa/Cryptomus)            │
│  - Checkout sessions                                        │
│  - Webhooks → Update subscription status                   │
└─────────────────────────────────────────────────────────────┘
```

### 3.2 Tech Stack

**Backend:**
- FastAPI 0.104+
- PyJWT 2.8+ (JWT tokens)
- python-jose (JWT validation)
- httpx (Google OAuth API calls)
- motor 3.3+ (async MongoDB driver)
- docker 7.0+ (Docker SDK for admin panel)
- yookassa 2.0+ (ЮKassa SDK, опционально)

**Database:**
- MongoDB 7.0+ (в infrastructure/docker-compose.yml)
- MongoDB Compass (для визуализации, опционально)

**Frontend:**
- Vanilla JS (текущий) или React (для админки)
- Google Identity Services library
- WebSocket для real-time логов

**Infrastructure:**
- Docker Compose
- MongoDB container в infrastructure/

### 3.3 MongoDB Schema

#### Collection: `users`
```javascript
{
  _id: ObjectId("..."),
  google_id: "1234567890",           // Уникальный ID от Google
  email: "user@example.com",
  name: "John Doe",
  picture: "https://...",            // Avatar URL
  subscription_plan: "free",         // "free" | "pro" | "enterprise"
  subscription_status: "active",     // "active" | "canceled" | "expired"
  subscription_expires_at: ISODate("2025-12-08"),
  role: "user",                      // "user" | "admin"
  created_at: ISODate("2025-11-08"),
  last_login: ISODate("2025-11-08"),
  
  // Rate limiting
  daily_requests_count: 15,          // Счетчик запросов за сегодня
  daily_requests_reset_at: ISODate("2025-11-09T00:00:00Z"),
  
  // Metadata
  total_requests: 1523,
  is_blocked: false                  // Admin может заблокировать
}

// Indexes
db.users.createIndex({ google_id: 1 }, { unique: true })
db.users.createIndex({ email: 1 }, { unique: true })
db.users.createIndex({ subscription_plan: 1 })
```

#### Collection: `subscriptions`
```javascript
{
  _id: ObjectId("..."),
  user_id: ObjectId("..."),
  plan: "pro",                       // "pro" | "enterprise"
  status: "active",                  // "active" | "canceled" | "expired"
  payment_provider: "yookassa",      // "yookassa" | "cryptomus"
  provider_subscription_id: "sub_...", // ID подписки у провайдера
  
  // Billing
  amount: 12.00,
  currency: "USD",
  billing_period: "monthly",         // "monthly" | "yearly"
  
  // Dates
  started_at: ISODate("2025-11-08"),
  current_period_start: ISODate("2025-11-08"),
  current_period_end: ISODate("2025-12-08"),
  canceled_at: null,
  
  // Metadata
  cancel_at_period_end: false,       // True если пользователь отменил
  metadata: {
    payment_method: "card",
    last_payment_id: "pay_..."
  }
}

// Indexes
db.subscriptions.createIndex({ user_id: 1 })
db.subscriptions.createIndex({ status: 1 })
db.subscriptions.createIndex({ current_period_end: 1 })
```

#### Collection: `usage_logs`
```javascript
{
  _id: ObjectId("..."),
  user_id: ObjectId("..."),
  endpoint: "/api/discussions",
  method: "GET",
  status_code: 200,
  timestamp: ISODate("2025-11-08T14:32:15Z"),
  response_time_ms: 45,
  
  // Metadata
  ip_address: "192.168.1.1",
  user_agent: "Mozilla/5.0..."
}

// Indexes
db.usage_logs.createIndex({ user_id: 1, timestamp: -1 })
db.usage_logs.createIndex({ timestamp: -1 })
db.usage_logs.createIndex({ endpoint: 1 })

// TTL Index: автоудаление старых логов через 90 дней
db.usage_logs.createIndex({ timestamp: 1 }, { expireAfterSeconds: 7776000 })
```

#### Collection: `refresh_tokens`
```javascript
{
  _id: ObjectId("..."),
  user_id: ObjectId("..."),
  token_hash: "sha256...",           // Хэш refresh token
  expires_at: ISODate("2025-12-08"),
  created_at: ISODate("2025-11-08"),
  last_used_at: ISODate("2025-11-08"),
  
  // Metadata
  ip_address: "192.168.1.1",
  user_agent: "Mozilla/5.0..."
}

// Indexes
db.refresh_tokens.createIndex({ token_hash: 1 }, { unique: true })
db.refresh_tokens.createIndex({ user_id: 1 })
db.refresh_tokens.createIndex({ expires_at: 1 }, { expireAfterSeconds: 0 })
```

#### Collection: `api_keys` (Enterprise only)
```javascript
{
  _id: ObjectId("..."),
  user_id: ObjectId("..."),
  name: "Production API Key",
  key_prefix: "sk_live_",            // Первые символы для UI
  key_hash: "sha256...",             // Хэш полного ключа
  
  // Limits
  rate_limit_per_minute: 60,
  last_used_at: ISODate("2025-11-08"),
  total_requests: 15234,
  
  // Status
  is_active: true,
  created_at: ISODate("2025-11-08"),
  expires_at: null                   // null = не истекает
}

// Indexes
db.api_keys.createIndex({ key_hash: 1 }, { unique: true })
db.api_keys.createIndex({ user_id: 1 })
```

#### Collection: `bookmarks` (Pro+)
```javascript
{
  _id: ObjectId("..."),
  user_id: ObjectId("..."),
  discussion_id: "ru_python_2025-11-03_001",
  
  // Metadata
  created_at: ISODate("2025-11-08"),
  note: "Интересная дискуссия про async"
}

// Indexes
db.bookmarks.createIndex({ user_id: 1, discussion_id: 1 }, { unique: true })
```

---

## 4. Implementation Plan

### Phase 1: Infrastructure & Database Setup (1 час)

**1.1 Добавить MongoDB в infrastructure**
```yaml
# infrastructure/docker-compose.yml
services:
  mongodb:
    image: mongo:7.0
    container_name: mongodb
    restart: always
    environment:
      MONGO_INITDB_ROOT_USERNAME: admin
      MONGO_INITDB_ROOT_PASSWORD: ${MONGO_PASSWORD}
    ports:
      - "27017:27017"
    volumes:
      - mongodb_data:/data/db
      - ./mongodb/init:/docker-entrypoint-initdb.d
    networks:
      - observability

volumes:
  mongodb_data:
```

**1.2 Создать init скрипт**
```javascript
// infrastructure/mongodb/init/01-init-db.js
db = db.getSiblingDB('tg_web');

// Create collections
db.createCollection('users');
db.createCollection('subscriptions');
db.createCollection('usage_logs');
db.createCollection('refresh_tokens');
db.createCollection('api_keys');
db.createCollection('bookmarks');

// Create indexes
db.users.createIndex({ google_id: 1 }, { unique: true });
db.users.createIndex({ email: 1 }, { unique: true });
// ... остальные индексы
```

**1.3 Обновить tg_web для подключения к MongoDB**
```yaml
# tg_web/docker-compose.yml
services:
  dashboard:
    environment:
      MONGODB_URL: mongodb://admin:${MONGO_PASSWORD}@mongodb:27017/
      MONGODB_DB: tg_web
    depends_on:
      - mongodb
    networks:
      - observability

networks:
  observability:
    external: true
    name: infrastructure_observability
```

### Phase 2: Backend Authentication (3 часа)

**2.1 Setup Google OAuth2**
- Создать проект в Google Cloud Console
- Настроить OAuth2 credentials
- Добавить authorized redirect URI: `http://localhost:8080/api/auth/callback`

**2.2 Implement Auth endpoints**
```python
# backend/routers/auth.py
@router.post("/auth/google")
async def google_auth(code: str):
    # 1. Обмен code на Google tokens
    # 2. Получить user info от Google
    # 3. Создать/обновить пользователя в MongoDB
    # 4. Сгенерировать JWT access + refresh tokens
    # 5. Вернуть tokens
    
@router.post("/auth/refresh")
async def refresh_token(refresh_token: str):
    # 1. Проверить refresh token в MongoDB
    # 2. Сгенерировать новый access token
    # 3. Обновить last_used_at
    
@router.post("/auth/logout")
async def logout(refresh_token: str):
    # 1. Удалить refresh token из MongoDB
```

**2.3 Implement JWT middleware**
```python
# backend/middleware/auth.py
async def verify_jwt_token(request: Request):
    # 1. Извлечь token из Authorization header
    # 2. Валидировать JWT signature
    # 3. Проверить expiration
    # 4. Загрузить пользователя из MongoDB
    # 5. Добавить в request.state.user
```

**2.4 MongoDB service layer**
```python
# backend/services/database.py
class MongoDBService:
    async def get_user_by_google_id(self, google_id: str)
    async def create_user(self, user_data: dict)
    async def update_user(self, user_id, updates: dict)
    async def save_refresh_token(self, user_id, token_hash)
    async def get_refresh_token(self, token_hash)
```

### Phase 3: Rate Limiting (1 час)

**3.1 Implement rate limiting middleware**
```python
# backend/middleware/rate_limit.py
async def rate_limit_check(request: Request):
    user = request.state.user
    
    if user.subscription_plan == "free":
        # Проверить счетчик в MongoDB
        today_count = await get_today_requests_count(user.id)
        if today_count >= 20:
            raise HTTPException(429, "Daily limit exceeded")
        
        # Инкрементировать счетчик
        await increment_request_count(user.id)
    
    # Pro и Enterprise - пропускаем
```

**3.2 Apply middleware to protected routes**
```python
# backend/main.py
app.add_middleware(
    AuthMiddleware,
    exclude_paths=["/api/auth/*", "/health", "/"]
)
app.add_middleware(
    RateLimitMiddleware,
    exclude_paths=["/api/auth/*"]
)
```

### Phase 4: Payment Integration (3 часа)

**4.1 Выбрать провайдера** (ЮKassa или Cryptomus)

**4.2 ЮKassa Integration**
```python
# backend/services/payments/yookassa.py
from yookassa import Configuration, Payment

class YookassaService:
    async def create_checkout_session(self, user_id, plan):
        # Создать Payment объект
        # Вернуть confirmation_url
        
    async def handle_webhook(self, payload):
        # Проверить signature
        # Обновить subscription в MongoDB
```

**4.3 Endpoints**
```python
# backend/routers/payments.py
@router.post("/payments/create-checkout")
async def create_checkout(plan: str, user: User = Depends(get_current_user)):
    # Создать сессию оплаты
    # Вернуть URL для redirect
    
@router.post("/payments/webhook")
async def payment_webhook(request: Request):
    # Обработать webhook от провайдера
    # Обновить subscription_plan пользователя
```

### Phase 5: Frontend Auth UI (2 часа)

**5.1 Login page**
```html
<!-- frontend/login.html -->
<div class="login-container">
  <h1>Welcome to TG Discussion Analytics</h1>
  <div id="google-signin-button"></div>
</div>

<script src="https://accounts.google.com/gsi/client"></script>
<script>
  google.accounts.id.initialize({
    client_id: 'YOUR_GOOGLE_CLIENT_ID',
    callback: handleGoogleLogin
  });
  
  async function handleGoogleLogin(response) {
    // Отправить code на backend /api/auth/google
    // Сохранить JWT tokens в localStorage
    // Redirect на dashboard
  }
</script>
```

**5.2 Protected routes**
```javascript
// frontend/js/auth.js
function checkAuth() {
  const token = localStorage.getItem('access_token');
  if (!token) {
    window.location.href = '/login.html';
    return;
  }
  
  // Проверить валидность через /api/auth/me
}

// Применить на dashboard
checkAuth();
```

**5.3 Profile page**
```html
<!-- frontend/profile.html -->
<div class="profile">
  <h2>Your Subscription: <span id="plan-name">Free</span></h2>
  <p>Requests today: <span id="requests-today">5</span> / 20</p>
  
  <button onclick="upgradeToPro()">Upgrade to Pro ($12/mo)</button>
  <button onclick="upgradeToEnterprise()">Upgrade to Enterprise ($49/mo)</button>
</div>
```

### Phase 6: Admin Panel (4 часа)

**6.1 Backend - Docker integration**
```python
# backend/services/docker_manager.py
import docker

class DockerManager:
    def __init__(self):
        self.client = docker.from_env()
    
    async def list_services(self):
        containers = self.client.containers.list(all=True)
        return [
            {
                "name": c.name,
                "status": c.status,
                "image": c.image.tags[0],
                "stats": c.stats(stream=False)
            }
            for c in containers
        ]
    
    async def start_service(self, name: str):
        container = self.client.containers.get(name)
        container.start()
    
    async def stop_service(self, name: str):
        container = self.client.containers.get(name)
        container.stop()
    
    async def get_logs(self, name: str, lines: int = 100):
        container = self.client.containers.get(name)
        return container.logs(tail=lines).decode('utf-8')
```

**6.2 Admin endpoints**
```python
# backend/routers/admin.py
from backend.middleware.auth import require_admin

@router.get("/admin/services", dependencies=[Depends(require_admin)])
async def list_services():
    return await docker_manager.list_services()

@router.post("/admin/services/{name}/start")
async def start_service(name: str, admin: User = Depends(require_admin)):
    await docker_manager.start_service(name)
    
@router.get("/admin/services/{name}/logs")
async def get_service_logs(name: str, lines: int = 100):
    return await docker_manager.get_logs(name, lines)
```

**6.3 Frontend Admin UI**
```html
<!-- frontend/admin.html -->
<div class="admin-panel">
  <h1>Service Management</h1>
  
  <div id="services-list">
    <!-- Динамически генерируется JS -->
    <div class="service-card">
      <h3>telegram-fetcher</h3>
      <span class="status running">Running</span>
      <div class="actions">
        <button onclick="stopService('telegram-fetcher')">Stop</button>
        <button onclick="restartService('telegram-fetcher')">Restart</button>
        <button onclick="viewLogs('telegram-fetcher')">Logs</button>
      </div>
    </div>
  </div>
</div>
```

**6.4 WebSocket для real-time логов**
```python
# backend/routers/admin.py
@router.websocket("/admin/services/{name}/logs/stream")
async def stream_logs(websocket: WebSocket, name: str):
    await websocket.accept()
    
    container = docker_manager.client.containers.get(name)
    for log in container.logs(stream=True, follow=True):
        await websocket.send_text(log.decode('utf-8'))
```

### Phase 7: Testing & Documentation (2 часа)

**7.1 Unit tests**
```python
# tests/test_auth.py
async def test_google_oauth_flow()
async def test_jwt_token_generation()
async def test_rate_limiting_free_user()
async def test_admin_access_denied()
```

**7.2 Integration tests**
```python
# tests/test_payments.py
async def test_yookassa_checkout_creation()
async def test_webhook_updates_subscription()
```

**7.3 Documentation**
- Обновить README.md с инструкциями по настройке Google OAuth
- Создать AUTHENTICATION.md с описанием flow
- Создать API_DOCUMENTATION.md с примерами запросов

---

## 5. Configuration

### Environment Variables

**tg_web/.env**
```bash
# MongoDB
MONGODB_URL=mongodb://admin:password@mongodb:27017/
MONGODB_DB=tg_web

# JWT
JWT_SECRET_KEY=your-secret-key-here-change-in-production
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=15
JWT_REFRESH_TOKEN_EXPIRE_DAYS=30

# Google OAuth2
GOOGLE_CLIENT_ID=your-google-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your-google-client-secret
GOOGLE_REDIRECT_URI=http://localhost:8080/api/auth/callback

# Payment Provider (ЮKassa)
YOOKASSA_SHOP_ID=your-shop-id
YOOKASSA_SECRET_KEY=your-secret-key
YOOKASSA_WEBHOOK_SECRET=your-webhook-secret

# OR Payment Provider (Cryptomus)
# CRYPTOMUS_MERCHANT_ID=your-merchant-id
# CRYPTOMUS_API_KEY=your-api-key

# Plans pricing
PLAN_PRO_PRICE=12.00
PLAN_ENTERPRISE_PRICE=49.00

# Admin
FIRST_ADMIN_EMAIL=admin@example.com

# App
APP_URL=http://localhost:8080
```

**infrastructure/.env**
```bash
MONGO_PASSWORD=strong-password-here
```

---

## 6. Security Considerations

### 6.1 JWT Security
- ✅ Use strong JWT_SECRET_KEY (min 32 characters)
- ✅ Short access token lifetime (15 min)
- ✅ Refresh tokens stored in DB (можно инвалидировать)
- ✅ HTTPS only in production
- ❌ Не хранить sensitive data в JWT payload

### 6.2 OAuth2 Security
- ✅ Validate Google token signature
- ✅ Check token audience matches client_id
- ✅ Use PKCE flow (опционально, для мобильных)

### 6.3 Payment Security
- ✅ Verify webhook signatures
- ✅ Validate payment amounts server-side
- ✅ Never trust frontend data
- ✅ Идемпотентность webhook обработки

### 6.4 Rate Limiting
- ✅ Rate limit на /api/auth/* endpoints (против brute-force)
- ✅ IP-based rate limiting (against DoS)
- ✅ Per-user rate limiting по тарифу

### 6.5 Admin Panel Security
- ✅ Строгая проверка admin role
- ✅ Audit log всех admin действий
- ✅ Docker socket только read-only (где возможно)
- ✅ 2FA для admin аккаунтов (опционально)

---

## 7. Success Metrics

### Launch Criteria (MVP)
- [ ] Google OAuth login работает
- [ ] JWT tokens генерируются и валидируются
- [ ] Free users имеют лимит 20 запросов/день
- [ ] Pro/Enterprise users имеют unlimited доступ
- [ ] ЮKassa checkout создается и работает
- [ ] Webhook обновляет subscription статус
- [ ] Admin панель показывает список сервисов
- [ ] Admin может start/stop сервисы
- [ ] Логи отображаются в реальном времени

### Business Metrics
- **Conversion Rate:** % Free → Pro users
- **Churn Rate:** % отмен подписок
- **ARPU:** Average Revenue Per User
- **Monthly Active Users:** Количество активных пользователей
- **API Usage:** Requests per user per plan

### Technical Metrics
- **Auth Success Rate:** % успешных логинов
- **Token Refresh Rate:** Как часто обновляются токены
- **Rate Limit Hit Rate:** % запросов с 429 ошибкой
- **Payment Success Rate:** % успешных платежей
- **Admin Panel Usage:** Количество действий в админке

---

## 8. Future Enhancements

### Phase 2 (After MVP)
- **Social auth:** GitHub, Telegram login
- **Team accounts:** Shared subscriptions для команд
- **Usage analytics dashboard:** Графики использования для пользователей
- **Email notifications:** Уведомления об истечении подписки
- **Referral program:** Скидки за приведенных друзей

### Phase 3 (Advanced)
- **API versioning:** /api/v2/* с breaking changes
- **Webhook subscriptions:** Пользователи могут подписаться на события
- **White-label:** Кастомный брендинг для Enterprise
- **Multi-tenancy:** Изоляция данных для Enterprise клиентов
- **GraphQL API:** Альтернатива REST для гибких запросов

---

## 9. Time Estimates

| Phase | Task | Time |
|-------|------|------|
| 1 | Infrastructure & MongoDB Setup | 1 hour |
| 2 | Backend Authentication | 3 hours |
| 3 | Rate Limiting | 1 hour |
| 4 | Payment Integration | 3 hours |
| 5 | Frontend Auth UI | 2 hours |
| 6 | Admin Panel | 4 hours |
| 7 | Testing & Documentation | 2 hours |
| **Total** | | **16 hours** |

**Recommended approach:** Implement in order, test after each phase.

---

## 10. Dependencies

### Python Packages (requirements.txt)
```txt
# Existing
fastapi==0.104.1
pydantic==2.5.0
uvicorn==0.24.0

# New for Auth
PyJWT==2.8.0
python-jose[cryptography]==3.3.0
httpx==0.25.0
passlib[bcrypt]==1.7.4

# MongoDB
motor==3.3.2
pymongo==4.6.0

# Docker SDK
docker==7.0.0

# Payment (choose one)
yookassa==2.4.0
# cryptomus-python==1.0.0  # if using Cryptomus

# Security
python-multipart==0.0.6
```

### Frontend Libraries
```html
<!-- Google Identity Services -->
<script src="https://accounts.google.com/gsi/client"></script>

<!-- Existing: Bootstrap 5.3.2 -->
```

### Infrastructure
- MongoDB 7.0
- Docker & Docker Compose

---

## 11. Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|-----------|
| Google OAuth quota exceeded | High | Implement caching, request quota increase |
| Payment provider downtime | High | Implement retry logic, queue webhooks |
| MongoDB connection issues | High | Connection pooling, health checks, auto-reconnect |
| Docker socket security | Medium | Read-only mount where possible, audit logs |
| JWT secret leaked | Critical | Rotate secrets regularly, use env vars, never commit |
| Rate limiting bypass | Medium | IP-based secondary limit, CAPTCHA for suspicious |

---

## 12. Rollback Plan

If issues arise in production:

1. **Auth не работает:**
   - Откатить на публичный доступ (без auth)
   - Feature flag: `REQUIRE_AUTH=false`

2. **Payment не работает:**
   - Временно выдать всем Pro доступ
   - Фиксить offline, применить платежи ретроактивно

3. **MongoDB недоступен:**
   - Fallback на SQLite (заранее подготовить миграцию)
   - Или read-only режим (без auth)

4. **Admin panel breaking services:**
   - Отключить admin endpoints
   - Управлять через CLI напрямую

---

## Status

- [x] TZ Created
- [ ] Infrastructure Setup
- [ ] Backend Implementation
- [ ] Frontend Implementation
- [ ] Testing
- [ ] Documentation
- [ ] Deployment

**Next Step:** Добавить MongoDB в infrastructure/docker-compose.yml
