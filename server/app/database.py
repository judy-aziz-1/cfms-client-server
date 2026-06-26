# ═══════════════════════════════════════════════════
#  database.py
#  SQLite connection + SQLAlchemy session
# ═══════════════════════════════════════════════════

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base  # fixed: moved from ext.declarative

DATABASE_URL = "sqlite:///./cfms.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# ── Dependency — use in every router ──────────────────
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()