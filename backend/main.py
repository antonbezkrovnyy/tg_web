"""FastAPI application for Telegram Discussions Dashboard.

Adds periodic background re-import of analyzer JSON files to keep MongoDB fresh.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import asyncio
import contextlib

from backend.api.discussions import router as discussions_router
from backend.routers.auth import router as auth_router
from backend.routers.admin import router as admin_router
from backend.services.database import db_service
from backend.config import API_TITLE, API_VERSION, DATA_PATH, REIMPORT_INTERVAL_SECONDS


# Lifespan context manager for startup/shutdown
async def _periodic_reimport_task():
    """Background loop performing periodic re-import.

    Runs forever until cancelled. Uses import lock inside db_service to serialize with manual imports.
    """
    interval = REIMPORT_INTERVAL_SECONDS
    if interval <= 0:
        # Disabled via config
        return
    # Initial delay: small sleep to avoid contention with startup auto-import
    await asyncio.sleep(5)
    while True:
        try:
            stats = await db_service.import_discussions_from_path(DATA_PATH)
            print(f"⟳ Periodic re-import ({interval}s): {stats}")
        except asyncio.CancelledError:
            # Graceful cancellation
            break
        except Exception as e:
            print(f"⚠ Periodic re-import failed: {e}")
        await asyncio.sleep(interval)


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 Starting up...")
    await db_service.connect()
    # Ensure indexes & auto-import discussions on startup
    try:
        await db_service.ensure_discussions_indexes()
        stats = await db_service.import_discussions_from_path(DATA_PATH)
        print(f"✓ Auto-import discussions: {stats}")
    except Exception as e:
        print(f"⚠ Auto-import failed: {e}")

    # Start periodic re-import background task (if enabled)
    periodic_task = None
    if REIMPORT_INTERVAL_SECONDS > 0:
        periodic_task = asyncio.create_task(_periodic_reimport_task())
        app.state.periodic_reimport_task = periodic_task
    else:
        print("⏸ Periodic re-import disabled (REIMPORT_INTERVAL_SECONDS<=0)")

    try:
        yield
    finally:
        print("🛑 Shutting down...")
        # Cancel periodic task
        task = getattr(app.state, "periodic_reimport_task", None)
        if task:
            task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await task
        await db_service.disconnect()


# Create FastAPI app
app = FastAPI(
    title=API_TITLE,
    version=API_VERSION,
    lifespan=lifespan
)

# CORS middleware for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check endpoint (must be before static files)
@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok"}

# Include API routers (must be before static files)
app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(discussions_router)

# Mount static files (frontend) - MUST BE LAST
# This catches all remaining routes and serves static files
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
