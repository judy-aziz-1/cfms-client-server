# ═══════════════════════════════════════════════════
#  main.py — FastAPI app entry point
# ═══════════════════════════════════════════════════

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from fastapi.staticfiles import StaticFiles 
import os 

from app.database import engine, Base
from app.routers import auth, files, users

# ── Create all DB tables on startup ───────────────────
Base.metadata.create_all(bind=engine)

# ── App ───────────────────────────────────────────────
app = FastAPI(
    title       = "CFMS — Central File Management System",
    description = "Server-Client file management API",
    version     = "1.0.0"
)

# ── CORS ──────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins     = ["*"],
    allow_credentials = True,
    allow_methods     = ["*"],
    allow_headers     = ["*"],
)

# ── Register routers ──────────────────────────────────
app.include_router(auth.router)
app.include_router(files.router)
app.include_router(users.router)

# ── Serve frontend files ──────────────────────────
CLIENT_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "client")
app.mount("/", StaticFiles(directory=CLIENT_DIR, html=True), name="static")

# ── Bearer token in Swagger UI ────────────────────────
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    schema = get_openapi(
        title       = app.title,
        version     = app.version,
        description = app.description,
        routes      = app.routes,
    )
    schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type":   "http",
            "scheme": "bearer",
        }
    }
    for path in schema["paths"].values():
        for method in path.values():
            method["security"] = [{"BearerAuth": []}]
    app.openapi_schema = schema
    return schema

app.openapi = custom_openapi

# ── Root ──────────────────────────────────────────────
@app.get("/")
def root():
    return {"message": "CFMS API is running", "docs": "http://localhost:8000/docs"}

@app.get("/health")
def health():
    return {"status": "ok"}