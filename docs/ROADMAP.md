# Web Dashboard Roadmap

## 🎯 Immediate Next Steps (30 minutes)

### Priority 1: Testing & Quick Fixes
- [ ] **Test Dashboard** - Open http://localhost:8080 in browser
  - [ ] Main page loads
  - [ ] 5 discussions display
  - [ ] Filters work (priority, complexity, value)
  - [ ] Sorting works
  - [ ] Detail modal opens (click card)
  - [ ] Stats modal shows (Stats button)
  - [ ] No console errors

- [ ] **Fix UTF-8 Encoding** - Russian characters display as `ÐÐ»Ð¾Ð±Ð°Ð»ÑÐ½ÑÐµ`
  - Add `ensure_ascii=False` to FastAPI JSONResponse
  - Rebuild Docker container
  - Verify Russian text displays correctly

- [ ] **Remove docker-compose warning**
  - Delete `version: '3.8'` line from docker-compose.yml
  - Warning: "the attribute `version` is obsolete"

---

## 🚀 Short-Term Improvements (1-2 hours)

### A. Search Feature (30 minutes)
**Priority: HIGH** - Most useful feature for users

Add full-text search input field:
- Input in filters section: "Search by topic or keywords"
- Backend: Filter discussions by search term
- Frontend: Update API call with search param

**Implementation**:
```python
# backend/api/discussions.py
@router.get("/api/discussions")
async def get_discussions(
    search: Optional[str] = None,  # NEW
    ...
):
    if search:
        search_lower = search.lower()
        discussions = [
            d for d in discussions 
            if search_lower in d['topic'].lower() 
            or any(search_lower in kw.lower() for kw in d['keywords'])
        ]
```

```javascript
// frontend/js/app.js
static getFilters() {
    const filters = {};
    const search = document.getElementById('searchInput').value;
    if (search) filters.search = search;
    // ... rest
}
```

**Files to modify**:
- `backend/api/discussions.py` (~10 lines)
- `frontend/index.html` (add input field)
- `frontend/js/app.js` (add to getFilters)

---

### B. Export Results (20 minutes)
**Priority: HIGH** - Easy to implement, useful

Add "Export" button to download filtered results:
- Export to JSON format
- Export to CSV format (optional)
- Downloads file to user's computer

**Implementation**:
```python
# backend/api/discussions.py
@router.get("/api/discussions/export")
async def export_discussions(
    format: str = "json",  # or "csv"
    # ... same filter params as get_discussions
):
    discussions = load_and_filter_discussions(...)
    
    if format == "csv":
        return CSVResponse(discussions)
    else:
        return JSONResponse(discussions)
```

```html
<!-- frontend/index.html -->
<button class="btn btn-outline-secondary" id="exportBtn">
    <i class="bi bi-download"></i> Export
</button>
```

**Files to modify**:
- `backend/api/discussions.py` (~30 lines)
- `frontend/index.html` (add button)
- `frontend/js/app.js` (export handler)

---

### C. Discussion Comparison Tool (60 minutes)
**Priority: MEDIUM** - Advanced feature

Compare multiple discussions side-by-side:
- Add checkboxes to discussion cards
- "Compare Selected (2)" button
- Modal with side-by-side comparison table

**Implementation**:
- Track selected discussion IDs in App state
- Fetch multiple discussions by ID
- Render comparison table

**Files to create/modify**:
- `frontend/js/comparison.js` (new file, ~150 lines)
- `frontend/index.html` (add comparison modal)
- `frontend/js/app.js` (selection state)

---

### D. Merge Discussions from UI (60 minutes)
**Priority: MEDIUM** - Integration with existing script

Integrate `scripts/merge_discussions.py`:
- Button "Merge Similar" on duplicate discussions
- Show preview of merged result
- Save merged discussion

**Implementation**:
```python
# backend/api/discussions.py
@router.post("/api/discussions/merge")
async def merge_discussions(discussion_ids: List[str]):
    # Call existing merge_discussions.py logic
    merged = merge_discussion_logic(discussion_ids)
    # Save to output directory
    save_merged_discussion(merged)
    return merged
```

**Files to modify**:
- `backend/api/discussions.py` (~50 lines)
- Import logic from `../../tg_analyzer/scripts/merge_discussions.py`
- Frontend: Add merge button and modal

---

## 🎨 UI/UX Enhancements (2-3 hours)

### E. Dark Mode (45 minutes)
**Priority: MEDIUM** - Popular UX feature

Toggle switch in navbar to switch themes:

**Implementation**:
```css
/* frontend/css/style.css */
[data-theme="dark"] {
    --bg-color: #1a1a1a;
    --text-color: #e0e0e0;
    --card-bg: #2d2d2d;
    --border-color: #444;
}

body {
    background-color: var(--bg-color);
    color: var(--text-color);
}
```

```javascript
// frontend/js/app.js
static toggleDarkMode() {
    const theme = document.body.dataset.theme === 'dark' ? 'light' : 'dark';
    document.body.dataset.theme = theme;
    localStorage.setItem('theme', theme);
}
```

**Files to modify**:
- `frontend/css/style.css` (~100 lines)
- `frontend/index.html` (add toggle switch)
- `frontend/js/app.js` (theme logic)

---

### F. Advanced Filters Panel (30 minutes)
**Priority: LOW** - Better UX for power users

Collapsible "Advanced Filters" section:
- Collapsed by default
- Button "Show Advanced Filters"
- Additional filters: sentiment, participant_count range, message_count range

**Implementation**:
```html
<div class="collapse" id="advancedFilters">
    <!-- Sentiment filter -->
    <!-- Participant count range -->
    <!-- Message count range -->
</div>
<button data-bs-toggle="collapse" data-bs-target="#advancedFilters">
    Advanced Filters
</button>
```

**Files to modify**:
- `frontend/index.html` (~50 lines)
- `frontend/js/app.js` (add to getFilters)

---

### G. Keyboard Shortcuts (30 minutes)
**Priority: LOW** - Power user feature

Add keyboard navigation:
- `Ctrl+K` - Focus on search input
- `Escape` - Close modal
- `Arrow keys` - Navigate between discussion cards
- `Enter` - Open selected card detail

**Implementation**:
```javascript
// frontend/js/app.js
document.addEventListener('keydown', (e) => {
    if (e.ctrlKey && e.key === 'k') {
        e.preventDefault();
        document.getElementById('searchInput').focus();
    }
    if (e.key === 'Escape') {
        // Close open modal
    }
    // ... other shortcuts
});
```

**Files to modify**:
- `frontend/js/app.js` (~50 lines)

---

### H. Loading Skeleton (45 minutes)
**Priority: LOW** - Better perceived performance

Show skeleton cards while data loads:

**Implementation**:
```css
.skeleton-card {
    background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
    background-size: 200% 100%;
    animation: loading 1.5s infinite;
}
```

**Files to modify**:
- `frontend/css/style.css` (~30 lines)
- `frontend/js/ui.js` (renderSkeletonCards function)

---

## 📊 Analytics & Monitoring (3-4 hours)

### I. Grafana Dashboard Integration (2 hours)
**Priority: MEDIUM** - Production monitoring

Integrate with existing `observability-stack`:
- Export metrics to Prometheus (requests, response time, errors)
- Send logs to Loki (structured JSON)
- Create Grafana dashboard

**Implementation**:
```python
# backend/main.py
from prometheus_client import Counter, Histogram, generate_latest

request_count = Counter('http_requests_total', 'Total HTTP requests')
request_duration = Histogram('http_request_duration_seconds', 'HTTP request duration')

@app.middleware("http")
async def metrics_middleware(request, call_next):
    start = time.time()
    response = await call_next(request)
    request_duration.observe(time.time() - start)
    request_count.inc()
    return response

@app.get("/metrics")
async def metrics():
    return Response(generate_latest())
```

**Files to modify**:
- `backend/main.py` (~30 lines)
- `requirements.txt` (add prometheus_client)
- `docker-compose.yml` (add prometheus/grafana services)

---

### J. Usage Analytics (1 hour)
**Priority: LOW** - Understand user behavior

Track user interactions:
- Most viewed discussions
- Popular filters
- Average session time
- Click-through rate on details

**Implementation**:
```python
# backend/api/analytics.py
from collections import Counter

analytics_db = {
    'views': Counter(),
    'filters': Counter(),
}

@router.post("/api/analytics/track")
async def track_event(event: AnalyticsEvent):
    analytics_db[event.type][event.value] += 1
```

**Files to create**:
- `backend/api/analytics.py` (~100 lines)
- `frontend/js/analytics.js` (~50 lines)

---

### K. Charts & Visualizations (2 hours)
**Priority: MEDIUM** - Better data insights

Add Chart.js visualizations:
- Timeline of discussions (line chart)
- Priority distribution (pie chart)
- Complexity vs Value (scatter plot)
- Keywords cloud (word cloud)

**Implementation**:
```html
<canvas id="timelineChart"></canvas>
<canvas id="priorityChart"></canvas>
```

```javascript
// frontend/js/charts.js
import Chart from 'chart.js/auto';

function renderTimeline(discussions) {
    new Chart(ctx, {
        type: 'line',
        data: groupByDate(discussions),
    });
}
```

**Files to create**:
- `frontend/js/charts.js` (~200 lines)
- Update `frontend/index.html` (add chart canvases)
- Add Chart.js CDN or npm package

---

## 🔐 Authentication & Users (4-6 hours)

### L. User Authentication (3 hours)
**Priority: MEDIUM** - Required for multi-user features

JWT-based authentication:
- Register endpoint (email, password)
- Login endpoint (returns JWT token)
- Protected routes (require valid token)
- User sessions

**Implementation**:
```python
# backend/api/auth.py
from fastapi.security import HTTPBearer
from jose import jwt

@router.post("/api/auth/register")
async def register(user: UserCreate):
    # Hash password, save to DB
    pass

@router.post("/api/auth/login")
async def login(credentials: Credentials):
    # Verify credentials, return JWT
    token = create_jwt_token(user.id)
    return {"access_token": token}
```

**Files to create**:
- `backend/api/auth.py` (~200 lines)
- `backend/models/user.py` (~50 lines)
- `frontend/js/auth.js` (~100 lines)

**Database required**: PostgreSQL for user storage

---

### M. Bookmarks/Favorites (2 hours)
**Priority: LOW** - Requires authentication

Save favorite discussions:
- Star icon on discussion cards
- "My Favorites" page
- Persist in database per user

**Implementation**:
```python
# backend/api/favorites.py
@router.post("/api/favorites/{discussion_id}")
async def add_favorite(discussion_id: str, user_id: int):
    # Save to DB: user_id -> discussion_id
    pass

@router.get("/api/favorites")
async def get_favorites(user_id: int):
    # Load user's favorites
    pass
```

**Database schema**:
```sql
CREATE TABLE favorites (
    user_id INT,
    discussion_id VARCHAR(100),
    created_at TIMESTAMP,
    PRIMARY KEY (user_id, discussion_id)
);
```

**Files to create**:
- `backend/api/favorites.py` (~100 lines)
- Update frontend with star icons

---

### N. Comments & Notes (2 hours)
**Priority: LOW** - Requires authentication

Users can add private notes:
- Comment section in detail modal
- Personal annotations per discussion
- Markdown support for notes

**Implementation**:
```python
# backend/api/notes.py
@router.post("/api/notes")
async def create_note(note: NoteCreate):
    # Save: user_id, discussion_id, content
    pass

@router.get("/api/notes/{discussion_id}")
async def get_notes(discussion_id: str, user_id: int):
    # Load user's notes for discussion
    pass
```

**Database schema**:
```sql
CREATE TABLE notes (
    id SERIAL PRIMARY KEY,
    user_id INT,
    discussion_id VARCHAR(100),
    content TEXT,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);
```

**Files to create**:
- `backend/api/notes.py` (~150 lines)
- Update `frontend/index.html` (notes section in modal)

---

## 🏗️ Architecture Improvements (2-3 hours)

### O. Database Integration (2 hours)
**Priority: HIGH** - Scalability

Move from JSON files to PostgreSQL:
- Faster queries with indexes
- Full-text search with `tsvector`
- Relationships (users, favorites, notes)

**Implementation**:
```python
# backend/database.py
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# backend/models/discussion.py
class Discussion(Base):
    __tablename__ = "discussions"
    id = Column(String, primary_key=True)
    topic = Column(String, index=True)
    content_vector = Column(TSVector)  # Full-text search
    # ... other fields
```

**Migration strategy**:
1. Keep JSON files as backup
2. Import existing discussions to DB
3. Update DiscussionLoader to read from DB
4. Add sync script (JSON → DB)

**Files to create**:
- `backend/database.py` (~50 lines)
- `backend/models/discussion.py` (~100 lines)
- `backend/crud/discussions.py` (~200 lines)
- Update `backend/services/discussion_loader.py`

---

### P. Caching Layer (1 hour)
**Priority: MEDIUM** - Performance

Redis for frequently accessed data:
- Cache stats for 5 minutes
- Cache discussion list for 1 minute
- Invalidate on new data upload

**Implementation**:
```python
# backend/cache.py
import redis

redis_client = redis.Redis(host='redis', port=6379)

def get_cached_discussions(key):
    cached = redis_client.get(key)
    if cached:
        return json.loads(cached)
    return None

def set_cached_discussions(key, data, ttl=60):
    redis_client.setex(key, ttl, json.dumps(data))
```

**Files to create**:
- `backend/cache.py` (~100 lines)
- Update `docker-compose.yml` (add redis service)
- Update `requirements.txt` (add redis)

---

### Q. Background Jobs (2 hours)
**Priority: LOW** - Advanced feature

Celery for async tasks:
- Refresh data from analyzer (cron job)
- Generate PDF reports
- Send email notifications

**Implementation**:
```python
# backend/tasks.py
from celery import Celery

celery_app = Celery('tasks', broker='redis://redis:6379/1')

@celery_app.task
def refresh_discussions():
    # Re-read JSON files from analyzer
    # Update cache
    pass

@celery_app.task
def generate_report(user_id, filters):
    # Generate PDF with filtered discussions
    # Email to user
    pass
```

**Files to create**:
- `backend/tasks.py` (~200 lines)
- `backend/celery_worker.py` (entry point)
- Update `docker-compose.yml` (add celery service)

---

## 🧪 Testing & Quality (3-4 hours)

### R. Unit Tests (2 hours)
**Priority: HIGH** - Code stability

Pytest for backend:
- Test DiscussionLoader
- Test API endpoints
- Test filters/sorting logic
- Mock data for tests

**Implementation**:
```python
# tests/test_api.py
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_get_discussions():
    response = client.get("/api/discussions")
    assert response.status_code == 200
    data = response.json()
    assert "discussions" in data
    assert "total" in data

def test_filter_by_priority():
    response = client.get("/api/discussions?priority=high")
    discussions = response.json()["discussions"]
    assert all(d["priority"] == "high" for d in discussions)
```

**Files to create**:
- `tests/conftest.py` (~50 lines, fixtures)
- `tests/test_api.py` (~300 lines)
- `tests/test_discussion_loader.py` (~100 lines)
- `tests/test_filters.py` (~150 lines)

**Run tests**:
```bash
pytest tests/ --cov=backend --cov-report=html
```

---

### S. E2E Tests (2 hours)
**Priority: MEDIUM** - UI stability

Playwright for frontend:
- Test filter functionality
- Test sorting
- Test pagination
- Test modal interactions

**Implementation**:
```javascript
// tests/e2e/test_dashboard.spec.js
const { test, expect } = require('@playwright/test');

test('should filter by priority', async ({ page }) => {
    await page.goto('http://localhost:8080');
    
    await page.check('[name="priority"][value="high"]');
    await page.click('#applyFilters');
    
    const cards = await page.locator('.discussion-card').all();
    const badges = await page.locator('.priority-badge').allTextContents();
    
    expect(badges.every(b => b.includes('HIGH'))).toBeTruthy();
});

test('should open detail modal', async ({ page }) => {
    await page.goto('http://localhost:8080');
    
    await page.locator('.discussion-card').first().click();
    
    await expect(page.locator('#detailModal')).toBeVisible();
    await expect(page.locator('.expert-section')).toHaveCount(5);
});
```

**Files to create**:
- `tests/e2e/test_dashboard.spec.js` (~300 lines)
- `playwright.config.js` (~50 lines)

**Run tests**:
```bash
npx playwright test
```

---

### T. CI/CD Pipeline (1 hour)
**Priority: MEDIUM** - Automation

GitHub Actions workflow:
- Run tests on PR
- Build Docker image
- Deploy to staging on merge to main

**Implementation**:
```yaml
# .github/workflows/ci.yml
name: CI/CD

on:
  pull_request:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - run: pip install -r requirements.txt -r requirements-dev.txt
      - run: pytest tests/
      
  build:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - run: docker build -t tg-web-dashboard .
      - run: docker push tg-web-dashboard
      
  deploy:
    needs: build
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    steps:
      - run: ssh user@server "cd /app && docker-compose pull && docker-compose up -d"
```

**Files to create**:
- `.github/workflows/ci.yml` (~100 lines)

---

## 🌐 Deployment & Production (2-3 hours)

### U. Production Deployment (2 hours)
**Priority: HIGH** - Go live

Deploy to VPS (DigitalOcean/AWS):
- Setup Ubuntu server
- Install Docker + Docker Compose
- Configure Nginx reverse proxy
- SSL certificate (Let's Encrypt)
- Environment-specific configs

**Nginx config**:
```nginx
server {
    listen 80;
    server_name dashboard.example.com;
    
    location / {
        proxy_pass http://localhost:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

**Deployment steps**:
1. Create VPS (2GB RAM, 50GB disk)
2. Install dependencies: `apt install docker docker-compose nginx certbot`
3. Clone repository: `git clone ...`
4. Configure `.env`: `cp .env.example .env`
5. Setup SSL: `certbot --nginx -d dashboard.example.com`
6. Start services: `docker-compose -f docker-compose.prod.yml up -d`

**Files to create**:
- `docker-compose.prod.yml` (~50 lines)
- `nginx.conf` (~30 lines)
- `deploy.sh` (deployment script, ~50 lines)

---

### V. Monitoring & Alerting (1 hour)
**Priority: HIGH** - Production reliability

Setup monitoring:
- Uptime monitoring (UptimeRobot)
- Error tracking (Sentry)
- Log aggregation (existing Loki)
- Alerts (email/Slack)

**Sentry integration**:
```python
# backend/main.py
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration

sentry_sdk.init(
    dsn=os.getenv("SENTRY_DSN"),
    integrations=[FastApiIntegration()],
    traces_sample_rate=1.0,
)
```

**Alert rules**:
- Error rate > 5% → Slack notification
- Response time > 2s → Email alert
- Service down > 1 min → SMS alert

**Files to modify**:
- `backend/main.py` (~10 lines)
- `requirements.txt` (add sentry-sdk)
- `.env.example` (SENTRY_DSN)

---

## 📱 Mobile & PWA (4-5 hours)

### W. Progressive Web App (3 hours)
**Priority: LOW** - Mobile experience

Convert to PWA:
- Service worker for offline mode
- Install prompt ("Add to Home Screen")
- Push notifications
- Offline data caching

**Implementation**:
```javascript
// frontend/sw.js (service worker)
self.addEventListener('install', (event) => {
    event.waitUntil(
        caches.open('tg-dashboard-v1').then((cache) => {
            return cache.addAll([
                '/',
                '/css/style.css',
                '/js/api.js',
                '/js/ui.js',
                '/js/app.js',
            ]);
        })
    );
});

self.addEventListener('fetch', (event) => {
    event.respondWith(
        caches.match(event.request).then((response) => {
            return response || fetch(event.request);
        })
    );
});
```

**Manifest**:
```json
{
    "name": "TG Discussions Dashboard",
    "short_name": "TG Dashboard",
    "start_url": "/",
    "display": "standalone",
    "background_color": "#ffffff",
    "theme_color": "#0d6efd",
    "icons": [
        {
            "src": "/icon-192.png",
            "sizes": "192x192",
            "type": "image/png"
        }
    ]
}
```

**Files to create**:
- `frontend/sw.js` (~100 lines)
- `frontend/manifest.json` (~30 lines)
- Update `frontend/index.html` (link manifest)

---

### X. Mobile App (optional, 10+ hours)
**Priority: VERY LOW** - Native experience

React Native wrapper:
- Native iOS/Android app
- Native push notifications
- App Store / Google Play distribution

**Not recommended for MVP** - web PWA is sufficient

---

## 🎯 Recommended Priority Order

### Phase 1: Quick Wins (Today, 2-3 hours)
1. ✅ Test Dashboard (30 min)
2. 🔧 Fix UTF-8 encoding (5 min)
3. 🔍 Add search feature (30 min)
4. 💾 Export to JSON (20 min)
5. 🎨 Dark mode (45 min)

### Phase 2: Core Features (This Week, 5-7 hours)
6. 📊 Grafana integration (2 hours)
7. 🗃️ PostgreSQL migration (2 hours)
8. 🧪 Unit tests (2 hours)
9. 📈 Redis caching (1 hour)

### Phase 3: Advanced Features (Next Week, 8-10 hours)
10. 🔐 Authentication (3 hours)
11. ⚖️ Comparison tool (1 hour)
12. 🔀 Merge from UI (1 hour)
13. 📱 PWA conversion (3 hours)
14. 🚀 Production deployment (2 hours)

### Phase 4: Polish & Scale (Future, 10+ hours)
15. 📊 Charts & visualizations (2 hours)
16. 🎮 Keyboard shortcuts (30 min)
17. ⭐ Bookmarks/favorites (2 hours)
18. 📝 Comments & notes (2 hours)
19. 🔄 Background jobs (2 hours)
20. 🧪 E2E tests (2 hours)

---

## 📝 Implementation Notes

### Quick Start Commands
```bash
# Start dashboard
cd tg_web
docker-compose up -d

# View logs
docker logs tg_web_dashboard -f

# Rebuild after changes
docker-compose up --build -d

# Run tests (when implemented)
pytest tests/ --cov=backend

# Run E2E tests (when implemented)
npx playwright test
```

### Before Starting Any Feature
1. Create feature branch: `git checkout -b feature/search`
2. Update this roadmap with checkboxes: `- [x] Search feature`
3. Implement in small increments
4. Test thoroughly
5. Update documentation
6. Create PR with description

### Success Metrics
- **Performance**: Page load < 2s, API response < 500ms
- **Quality**: Test coverage > 80%, no console errors
- **UX**: User can find any discussion in < 30s
- **Reliability**: Uptime > 99.9%, error rate < 1%

---

## 🤝 Contributing

When implementing features:
1. Follow existing code style (black, isort, ESLint)
2. Add type hints (Python) and JSDoc (JavaScript)
3. Write tests for new functionality
4. Update this roadmap with progress
5. Document in README.md

---

**Last Updated**: 2025-11-08  
**Status**: MVP Complete, Ready for Phase 1 Quick Wins
