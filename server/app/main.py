# ═══════════════════════════════════════════════════
#  main.py — FastAPI app entry point
# ═══════════════════════════════════════════════════

import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from fastapi.staticfiles import StaticFiles
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from app.config import FRONTEND_ORIGIN
from app.database import engine, Base
from app.routers import auth, files, users
from app.limiter import limiter

# ── Logging ───────────────────────────────────────────
logging.basicConfig(
    level   = logging.INFO,
    format  = "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt = "%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("cfms")

# ── Rate limiter ──────────────────────────────────────
limiter = Limiter(key_func=get_remote_address)

# ── App ───────────────────────────────────────────────
app = FastAPI(
    title       = "CFMS — Central File Management System",
    description = "Server-Client file management API",
    version     = "1.0.0"
)

# ── Startup event ─────────────────────────────────────
@app.on_event("startup")
async def startup():
    Base.metadata.create_all(bind=engine)
    logger.info("CFMS server started — DB tables ready")

# ── Limiter ───────────────────────────────────────────
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# ── CORS ──────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins     = [FRONTEND_ORIGIN, "http://127.0.0.1:5500"],
    allow_credentials = True,
    allow_methods     = ["*"],
    allow_headers     = ["*"],
)

# ── Register routers ──────────────────────────────────
app.include_router(auth.router)
app.include_router(files.router)
app.include_router(users.router)

# ── Serve frontend ────────────────────────────────────
import os
CLIENT_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "client")
app.mount("/", StaticFiles(directory=CLIENT_DIR, html=True), name="static")

# ── Swagger Bearer Auth ───────────────────────────────
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    schema = get_openapi(
        title=app.title, version=app.version,
        description=app.description, routes=app.routes,
    )
    schema["components"]["securitySchemes"] = {
        "BearerAuth": {"type": "http", "scheme": "bearer"}
    }
    for path in schema["paths"].values():
        for method in path.values():
            method["security"] = [{"BearerAuth": []}]
    app.openapi_schema = schema
    return schema

app.openapi = custom_openapi

@app.get("/health")
def health():
    return {"status": "ok"}