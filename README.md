# TG Web - Telegram Chat Discussions Web Application

> Веб-приложение для публикации, поиска и подписки на дискуссии из Telegram чатов

## 🎯 Описание

**TG Web** — это полноценное веб-приложение для просмотра, поиска и подписки на проанализированные дискуссии из Telegram чатов. Часть экосистемы:

- **python-tg** (Fetcher): Собирает сообщения из Telegram
- **tg_analyzer** (Analyzer): Анализирует и извлекает дискуссии с помощью GigaChat
- **tg_web** (Web App): Публикует результаты для пользователей

## ✨ Основные возможности

### MVP
- 📊 **Публикация дискуссий**: Красивое отображение проанализированных обсуждений
- 🔍 **Поиск**: Full-text search по темам, ключевым словам, контенту
- 🏷️ **Фильтрация**: По приоритету, сложности, дате, ключевым словам
- 📧 **Подписки**: Email digest и RSS feeds для новых дискуссий
- 💳 **Монетизация**: Freemium модель с платными подписками

### Future Features
- 📈 Analytics & Trends
- 💬 Social features (комментарии, лайки)
- 🌍 Multi-language support
- 🔌 API для разработчиков

## 🏗️ Архитектура

```
┌─────────────┐      ┌──────────────┐      ┌─────────────┐
│  python-tg  │─────▶│ tg_analyzer  │─────▶│   tg_web    │
│  (Fetcher)  │      │  (Analyzer)  │      │  (Web App)  │
└─────────────┘      └──────────────┘      └─────────────┘
                                                   │
                                                   ▼
                                            ┌──────────────┐
                                            │  PostgreSQL  │
                                            │  discussions │
                                            │     users    │
                                            └──────────────┘
```

## 🛠️ Tech Stack

### Backend
- **Framework**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL 15
- **ORM**: SQLAlchemy 2.0 (async)
- **Auth**: JWT tokens
- **Email**: SendGrid
- **Payments**: YooKassa

### Frontend
- **Framework**: React 18 + TypeScript
- **UI**: TailwindCSS + shadcn/ui
- **State**: Zustand
- **HTTP**: TanStack Query
- **Build**: Vite

### Infrastructure
- **Containerization**: Docker + Docker Compose
- **Proxy**: Nginx
- **Observability**: Loki + Prometheus + Grafana
- **CI/CD**: GitHub Actions

## 📂 Структура проекта

```
tg_web/
├── backend/           # FastAPI application
│   ├── src/
│   │   ├── api/       # API endpoints
│   │   ├── core/      # Config, security, database
│   │   ├── models/    # SQLAlchemy models
│   │   ├── services/  # Business logic
│   │   └── repositories/
│   ├── tests/
│   └── requirements.txt
├── frontend/          # React application
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── hooks/
│   │   └── api/
│   └── package.json
├── docker-compose.yml
└── docs/
    └── tech_task/
        └── TZ-web-application.md
```

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Node.js 18+ (для локальной разработки frontend)
- Python 3.11+ (для локальной разработки backend)

### Development Setup

1. **Clone repository**
```bash
git clone https://github.com/antonbezkrovnyy/tg_web.git
cd tg_web
```

2. **Setup environment**
```bash
cp .env.example .env
# Отредактируйте .env с вашими credentials
```

3. **Start services**
```bash
docker-compose up --build
```

4. **Access application**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Local Development (без Docker)

**Backend:**
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Run database migrations
alembic upgrade head

# Start dev server
uvicorn src.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## 📊 Subscription Tiers

| Feature | Free | Pro (500₽/мес) | Business (2000₽/мес) |
|---------|------|----------------|----------------------|
| История дискуссий | 7 дней | 1 год | Безлимитно |
| Приоритеты | Только high | Все | Все |
| Количество чатов | 1 | 5 | Безлимитно |
| Email digest | ❌ | ✅ | ✅ |
| API доступ | ❌ | ❌ | ✅ |
| Webhooks | ❌ | ❌ | ✅ |

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest --cov=src tests/

# Frontend tests
cd frontend
npm run test
npm run test:coverage
```

## 📈 Roadmap

### Q1 2026
- [ ] MVP release
- [ ] Beta testing (50 users)
- [ ] Public launch
- [ ] 500+ MAU

### Q2 2026
- [ ] Analytics dashboard
- [ ] Trend analysis
- [ ] Multi-chat comparison
- [ ] 2,000+ MAU, 50+ paid subscribers

### Q3 2026
- [ ] Social features (comments, likes)
- [ ] Expert badges
- [ ] Job board integration

### Q4 2026
- [ ] Multi-language support
- [ ] Discord/Slack integration
- [ ] API marketplace

## 📝 Documentation

- [Техническое задание](docs/tech_task/TZ-web-application.md)
- [API Documentation](http://localhost:8000/docs) (после запуска)
- [Frontend Components](frontend/src/components/README.md) (coming soon)

## 🤝 Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) first.

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

## 🔗 Related Projects

- [python-tg](https://github.com/antonbezkrovnyy/python-tg) - Telegram message fetcher
- [tg_analyzer](https://github.com/antonbezkrovnyy/tg_analyzer) - GigaChat discussion analyzer
- [observability-stack](https://github.com/antonbezkrovnyy/observability-stack) - Monitoring infrastructure

## 📧 Contact

Anton Bezkrovnyy - [@antonbezkrovnyy](https://github.com/antonbezkrovnyy)

Project Link: [https://github.com/antonbezkrovnyy/tg_web](https://github.com/antonbezkrovnyy/tg_web)
