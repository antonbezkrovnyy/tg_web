# Quick Start Guide

## 🚀 Fastest Way to Run

```bash
cd tg_web
docker-compose up --build
```

Open: http://localhost:8080

## 📋 Prerequisites

1. Docker and Docker Compose installed
2. `tg_analyzer` has generated output data in `../tg_analyzer/output/`
   - At least one chat directory (e.g., `ru_python/`)
   - At least one JSON file (e.g., `discussions_2025-11-05.json`)

## 🧪 Test Setup (Optional)

Test before running Docker:

```bash
# Install dependencies (optional, for local testing)
pip install -r requirements.txt

# Run test script
python test_setup.py
```

## 🐳 Docker Commands

```bash
# Build and start
docker-compose up --build

# Start in background
docker-compose up -d

# View logs
docker-compose logs -f web_dashboard

# Stop
docker-compose down

# Rebuild after code changes
docker-compose up --build --force-recreate
```

## 🌐 Access

- **Dashboard**: http://localhost:8080
- **API Docs**: http://localhost:8080/docs (Swagger)
- **Health Check**: http://localhost:8080/health

## 🔍 Troubleshooting

### No discussions found

Check data path:
```bash
ls ../tg_analyzer/output/
```

Should see:
```
ru_python/
  discussions_2025-11-05.json
  discussions_2025-11-06.json
pythonstepikchat/
  discussions_2025-11-05.json
```

### Container won't start

Check logs:
```bash
docker-compose logs web_dashboard
```

Common issues:
- Port 8080 already in use: Change in `docker-compose.yml`
- Volume path wrong: Adjust `../tg_analyzer/output` in `docker-compose.yml`

### Frontend not loading

Check browser console (F12), verify:
- No CORS errors
- Static files loading (api.js, ui.js, app.js)
- API endpoints responding: http://localhost:8080/api/chats

## 📝 API Testing

```bash
# List chats
curl http://localhost:8080/api/chats

# List dates
curl http://localhost:8080/api/dates

# Get discussions (with filters)
curl "http://localhost:8080/api/discussions?priority=high&sort_by=date&sort_order=desc"

# Get statistics
curl http://localhost:8080/api/stats

# Get discussion detail
curl http://localhost:8080/api/discussions/ru_python_2025-11-05_0
```

## 🎨 UI Features

1. **Filters**: Priority, Complexity, Value, Chat, Date Range
2. **Sorting**: By date, priority, complexity, value, messages
3. **Pagination**: 20 discussions per page (default)
4. **Detail View**: Click any discussion card
5. **Statistics**: Click "Stats" button in navbar

## 🔧 Configuration

Edit `docker-compose.yml`:

```yaml
environment:
  - DATA_PATH=/data  # Path inside container (don't change)
  
volumes:
  - ../tg_analyzer/output:/data:ro  # Change left side to your path
  
ports:
  - "8080:8080"  # Change left side if port conflict
```

## 📚 More Info

See full README.md for:
- API documentation
- Development setup
- Architecture details
- Testing guidelines
