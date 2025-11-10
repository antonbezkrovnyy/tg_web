"""Configuration for the web dashboard."""

import os
from pathlib import Path

# Path to analyzer output directory (will be mounted as volume in Docker)
DATA_PATH = Path(os.getenv("DATA_PATH", "../tg_analyzer/output"))

# API settings
API_PREFIX = "/api"
API_TITLE = "Telegram Discussions Analyzer API"
API_VERSION = "1.0.0"

# Pagination
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100

# Periodic re-import interval (seconds). Default: 900 (15 minutes)
REIMPORT_INTERVAL_SECONDS = int(os.getenv("REIMPORT_INTERVAL_SECONDS", "900"))
