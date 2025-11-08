"""FastAPI application for Telegram Discussions Dashboard."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.api.discussions import router as discussions_router
from backend.config import API_TITLE, API_VERSION

# Create FastAPI app
app = FastAPI(title=API_TITLE, version=API_VERSION)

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
app.include_router(discussions_router)

# Mount static files (frontend) - MUST BE LAST
# This catches all remaining routes and serves static files
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
