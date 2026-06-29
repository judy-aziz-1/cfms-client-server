# ═══════════════════════════════════════════════════
#  config.py — Central configuration
#  All paths and env vars in one place
# ═══════════════════════════════════════════════════

import os
from pathlib import Path
# Add this at the very top of config.py
from dotenv import load_dotenv
load_dotenv()

# ── Base directory (always points to server/app/../..) ─
BASE_DIR = Path(__file__).resolve().parent.parent  # = server/

# ── Database ──────────────────────────────────────────
DATABASE_URL = f"sqlite:///{BASE_DIR / 'cfms.db'}"

# ── File storage ──────────────────────────────────────
STORAGE_DIR = str(BASE_DIR / "storage")
os.makedirs(STORAGE_DIR, exist_ok=True)

# ── Environment variables ─────────────────────────────
BASE_URL        = os.getenv("BASE_URL",        "http://localhost:8000")
FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:5500")
JWT_SECRET      = os.getenv("JWT_SECRET")

if not JWT_SECRET:
    raise RuntimeError("JWT_SECRET is not set. Create server/.env with JWT_SECRET=...")